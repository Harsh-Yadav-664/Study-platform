"""Advanced dynamic programming: LIS, edit distance, knapsack, palindromes, intervals, regex, bitmask TSP, squares."""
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

def _lis_big():
    rnd = random.Random(1201)
    a = [rnd.randint(-10**6, 10**6) for _ in range(40000)]
    b = list(range(1, 30001))
    return [f"40000\n{' '.join(map(str, a))}", f"30000\n{' '.join(map(str, b))}"]


def _edit_big():
    rnd = random.Random(1202)
    a = "".join(rnd.choice("abcde") for _ in range(1000))
    b = list(a)
    for _ in range(150):
        b[rnd.randrange(len(b))] = rnd.choice("abcdefgh")
    return [f"{a}\n{''.join(b)[50:]}"]


def _knap_big():
    rnd = random.Random(1203)
    items = "\n".join(f"{rnd.randint(1, 10000)} {rnd.randint(1, 10**9)}" for _ in range(100))
    return [f"100 10000\n{items}"]


def _split_big():
    rnd = random.Random(1204)
    a = [rnd.randint(1, 500) for _ in range(200)]
    if sum(a) % 2:
        a[0] += 1 if a[0] < 500 else -1
    b = [2 * rnd.randint(1, 250) for _ in range(199)] + [1]
    return [f"200\n{' '.join(map(str, a))}", f"200\n{' '.join(map(str, b))}"]


def _pal_big():
    rnd = random.Random(1205)
    half = "".join(rnd.choice("ab") for _ in range(300))
    return ["a" * 1000, "".join(rnd.choice("abc") for _ in range(350)) + half + half[::-1] + "c" * 50]


def _count_pal_big():
    rnd = random.Random(1206)
    return ["z" * 1000, "".join(rnd.choice("ab") for _ in range(1000))]


def _pots_big():
    rnd = random.Random(1207)
    return [f"200\n{_rand_line(1207, 200, 0, 100)}", f"200\n{' '.join(str(rnd.choice([0, 1, 100])) for _ in range(200))}"]


def _regex_big():
    rnd = random.Random(1208)
    text = "a" * 500
    pat = "a*" * 249 + "b"
    t2 = "".join(rnd.choice("ab") for _ in range(500))
    p2 = ".*" + t2[100:140] + "." * 20 + "a*b*.*" + t2[-30:]
    return [f"{text}\n{pat}", f"{t2}\n{p2}"]


def _tour_big():
    rnd = random.Random(1209)
    n = 13
    rows = [" ".join("0" if i == j else str(rnd.randint(1, 10**6)) for j in range(n)) for i in range(n)]
    return [f"{n}\n" + "\n".join(rows)]


def _square_big():
    rnd = random.Random(1210)
    rows = ["".join("1" if rnd.random() < 0.93 else "0" for _ in range(500)) for _ in range(500)]
    return ["500 500\n" + "\n".join(rows), "500 500\n" + "\n".join(["1" * 500] * 500)]


PY_ARRAY = r"""
    import sys


    @FN


    def main() -> None:
        data = sys.stdin.read().split()
        n = int(data[0])
        values = [int(x) for x in data[1 : 1 + n]]
        print(solve(values))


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
        vector<int> values(n);
        for (auto& v : values) cin >> v;
        cout << solve(values) << '\n';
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
            int[] values = new int[n];
            for (int i = 0; i < n; i++) values[i] = nextInt();
            System.out.println(solve(values));
        }
    }
"""

# Read one string; call solve(s); print the result.
PY_STR = r"""
    import sys


    @FN


    def main() -> None:
        s = sys.stdin.read().split()[0]
        print(solve(s))


    main()
"""

CPP_STR = r"""
    #include <bits/stdc++.h>
    using namespace std;

    @FN

    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        string s;
        cin >> s;
        cout << solve(s) << '\n';
    }
"""

JAVA_STR = r"""
    import java.io.*;
    import java.util.*;

    public class Main {
        @IO

        @FN

        public static void main(String[] args) throws IOException {
            String s = next();
            System.out.println(solve(s));
        }
    }
"""

# Read two strings; call solve(a, b); print the result.
PY_TWO = r"""
    import sys


    @FN


    def main() -> None:
        data = sys.stdin.read().split()
        print(solve(data[0], data[1]))


    main()
"""

CPP_TWO = r"""
    #include <bits/stdc++.h>
    using namespace std;

    @FN

    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        string a, b;
        cin >> a >> b;
        cout << solve(a, b) << '\n';
    }
"""

JAVA_TWO = r"""
    import java.io.*;
    import java.util.*;

    public class Main {
        @IO

        @FN

        public static void main(String[] args) throws IOException {
            String a = next();
            String b = next();
            System.out.println(solve(a, b));
        }
    }
"""

PROBLEMS = [
    # ------------------------------------------------------------ 1
    problem(
        id="rising-scores-subsequence-fast",
        title="Longest rising streak of scores (fast)",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "binary-search"],
        related=["algo-dp-lis", "algo-dp-optimise"],
        statement="""
            A batter's scores over `n` matches are listed in order. A selector wants to show the **longest
            strictly rising** sequence of scores, picking matches in their original order but allowed to skip any
            matches in between. For scores `12 40 7 35 50 18 61` one such sequence is `12 35 50 61`.

            Print the length of the longest strictly increasing subsequence. With `n` up to `5·10^4`, an `O(n²)`
            solution is too slow.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the scores in order.",
        output_format="Print one integer: the length.",
        constraints=["1 ≤ n ≤ 5·10^4", "-10^9 ≤ score ≤ 10^9"],
        hints=[
            "The `O(n²)` DP asks, for every `i`, about all `j < i`. Can you keep a smaller summary of the past?",
            "For each length `L`, remember the **smallest possible last value** of a rising sequence of length `L`. That list is always sorted.",
            "For a new score `x`, binary-search the first entry `≥ x` and replace it (or append if none). The list's length is the answer.",
        ],
        approach="""
            Keep an array `tails`, where `tails[L-1]` is the smallest value that can end a strictly increasing
            subsequence of length `L` among the scores seen so far. A smaller tail is never worse: anything that
            could extend a sequence ending in a bigger value can also extend one ending in a smaller value.

            `tails` is strictly increasing (a length-`L+1` sequence contains a length-`L` one with a smaller end).
            For each new score `x`:

            - find the first position `p` with `tails[p] ≥ x` (lower bound);
            - if there's none, `x` extends the longest sequence, so append it;
            - otherwise set `tails[p] = x`, a better (smaller) tail for length `p+1`.

            The answer is `len(tails)`. Each step is one binary search: **O(n log n) time, O(n) space**.

            Traps: use **lower bound** (`≥ x`) for *strictly* increasing — upper bound would allow equal scores
            and solve the non-decreasing version. Also, `tails` is not itself a valid subsequence; only its length
            is meaningful.
        """,
        complexity="O(n log n) time, O(n) space",
        **_langs(
            py=(
                PY_ARRAY.replace("import sys\n", "import sys\n    from bisect import bisect_left\n", 1),
                r"""
                    def solve(values: list[int]) -> int:
                        # Return the length of the longest strictly increasing subsequence.
                        return 0
                """,
                r"""
                    def solve(values: list[int]) -> int:
                        tails: list[int] = []
                        for x in values:
                            p = bisect_left(tails, x)
                            if p == len(tails):
                                tails.append(x)
                            else:
                                tails[p] = x
                        return len(tails)
                """,
            ),
            cpp=(
                CPP_ARRAY,
                r"""
                    // Return the length of the longest strictly increasing subsequence.
                    int solve(const vector<int>& values) {
                        return 0;
                    }
                """,
                r"""
                    int solve(const vector<int>& values) {
                        vector<int> tails;
                        for (int x : values) {
                            auto it = lower_bound(tails.begin(), tails.end(), x);
                            if (it == tails.end()) tails.push_back(x);
                            else *it = x;
                        }
                        return tails.size();
                    }
                """,
            ),
            java=(
                JAVA_ARRAY,
                r"""
                    // Return the length of the longest strictly increasing subsequence.
                    static int solve(int[] values) {
                        return 0;
                    }
                """,
                r"""
                    static int solve(int[] values) {
                        int[] tails = new int[values.length];
                        int size = 0;
                        for (int x : values) {
                            int lo = 0, hi = size; // first index with tails[idx] >= x
                            while (lo < hi) {
                                int mid = (lo + hi) >>> 1;
                                if (tails[mid] < x) lo = mid + 1;
                                else hi = mid;
                            }
                            tails[lo] = x;
                            if (lo == size) size++;
                        }
                        return size;
                    }
                """,
            ),
        ),
        tests=[
            "7\n12 40 7 35 50 18 61",
            "6\n5 5 5 6 6 7",
            "1\n42",
            "5\n9 7 5 3 1",
            "5\n1 2 3 4 5",
            "8\n-3 -10 -2 -8 0 -1 4 2",
            "9\n3 1 4 1 5 9 2 6 5",
            "6\n1000000000 -1000000000 0 999999999 -999999999 1",
            "10\n20 1 19 2 18 3 17 4 16 5",
        ],
        big=_lis_big,
    ),
    # ------------------------------------------------------------ 2
    problem(
        id="typo-fix-min-keystrokes",
        title="Fewest edits to fix a typo",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings"],
        related=["algo-dp-2d"],
        statement="""
            A spell-checker measures how far a typed word `a` is from a dictionary word `b`. One **edit** is
            inserting one character, deleting one character, or replacing one character with another. For example
            `chapati` becomes `chapatti` with one insertion.

            Print the smallest number of edits that turns `a` into `b`.
        """,
        input_format="The first line has `a`. The second line has `b`.",
        output_format="Print the minimum number of edits.",
        constraints=["1 ≤ |a|, |b| ≤ 1000", "lowercase letters only"],
        hints=[
            "Look at the last characters. If they're equal, do they cost anything?",
            "Let `E[i][j]` be the answer for the first `i` letters of `a` and the first `j` of `b`. What are `E[i][0]` and `E[0][j]`?",
            "If `a[i-1] == b[j-1]`: `E[i-1][j-1]`. Else `1 + min(E[i-1][j]` (delete)`, E[i][j-1]` (insert)`, E[i-1][j-1]` (replace)`)`.",
        ],
        approach="""
            Let `E[i][j]` be the fewest edits turning the prefix `a[0..i-1]` into `b[0..j-1]`. Turning `i` letters
            into nothing takes `i` deletions, so `E[i][0] = i`; likewise `E[0][j] = j`.

            For `i, j ≥ 1`, think about the last letters:

            - if `a[i-1] == b[j-1]`, they can be kept for free: `E[i][j] = E[i-1][j-1]`;
            - otherwise the last edit is one of three: **delete** `a[i-1]` (`E[i-1][j] + 1`), **insert** `b[j-1]`
              (`E[i][j-1] + 1`), or **replace** `a[i-1]` by `b[j-1]` (`E[i-1][j-1] + 1`). Take the minimum.

            Filling row by row makes every needed value ready. That's **O(|a| · |b|) time**, and since each row
            only uses the previous one, **O(|b|) space**.

            Traps: forgetting the base row and column (they are not zero), and, when you squeeze into one row,
            overwriting the diagonal value `E[i-1][j-1]` before you use it — save it in a variable first.
        """,
        complexity="O(|a| · |b|) time, O(|b|) space",
        **_langs(
            py=(
                PY_TWO,
                r"""
                    def solve(a: str, b: str) -> int:
                        # Return the minimum number of insert/delete/replace edits turning a into b.
                        return 0
                """,
                r"""
                    def solve(a: str, b: str) -> int:
                        m = len(b)
                        prev = list(range(m + 1))
                        for i, ch in enumerate(a, 1):
                            cur = [i] + [0] * m
                            for j in range(1, m + 1):
                                if ch == b[j - 1]:
                                    cur[j] = prev[j - 1]
                                else:
                                    cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
                            prev = cur
                        return prev[m]
                """,
            ),
            cpp=(
                CPP_TWO,
                r"""
                    // Return the minimum number of insert/delete/replace edits turning a into b.
                    int solve(const string& a, const string& b) {
                        return 0;
                    }
                """,
                r"""
                    int solve(const string& a, const string& b) {
                        int n = a.size(), m = b.size();
                        vector<int> prev(m + 1), cur(m + 1);
                        iota(prev.begin(), prev.end(), 0);
                        for (int i = 1; i <= n; i++) {
                            cur[0] = i;
                            for (int j = 1; j <= m; j++)
                                cur[j] = a[i - 1] == b[j - 1] ? prev[j - 1]
                                                              : 1 + min({prev[j], cur[j - 1], prev[j - 1]});
                            swap(prev, cur);
                        }
                        return prev[m];
                    }
                """,
            ),
            java=(
                JAVA_TWO,
                r"""
                    // Return the minimum number of insert/delete/replace edits turning a into b.
                    static int solve(String a, String b) {
                        return 0;
                    }
                """,
                r"""
                    static int solve(String a, String b) {
                        int n = a.length(), m = b.length();
                        int[] prev = new int[m + 1], cur = new int[m + 1];
                        for (int j = 0; j <= m; j++) prev[j] = j;
                        for (int i = 1; i <= n; i++) {
                            cur[0] = i;
                            for (int j = 1; j <= m; j++) {
                                if (a.charAt(i - 1) == b.charAt(j - 1)) cur[j] = prev[j - 1];
                                else cur[j] = 1 + Math.min(prev[j - 1], Math.min(prev[j], cur[j - 1]));
                            }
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
            "chapati\nchapatti",
            "monday\nsunday",
            "a\na",
            "a\nb",
            "abc\nabcxyz",
            "rajasthan\njaipur",
            "aaaa\nbbbb",
            "biryani\nbriyani",
            "pneumonia\nmonsoon",
            "z\nzzzzzzzzzz",
        ],
        big=_edit_big,
    ),
    # ------------------------------------------------------------ 3
    problem(
        id="trek-bag-best-value",
        title="Packing the trekking bag",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "knapsack"],
        related=["algo-dp-knapsack"],
        statement="""
            Before a Himalayan trek you can carry at most `W` grams. There are `n` items you could pack; item `i`
            weighs `w[i]` grams and is worth `v[i]` points of usefulness. Each item can be packed **at most once**
            (you can't take half a tent, or two of the same stove).

            Print the largest total usefulness of a set of items whose total weight is at most `W`.
        """,
        input_format="""
            The first line has `n` and `W`. Each of the next `n` lines has `w[i]` and `v[i]`.
        """,
        output_format="Print the maximum total value.",
        constraints=["1 ≤ n ≤ 100", "1 ≤ W ≤ 10^4", "1 ≤ w[i] ≤ 10^4", "1 ≤ v[i] ≤ 10^9 (use 64-bit totals)"],
        hints=[
            "Sorting by value per gram and grabbing greedily fails. Try `W = 10` with items `(6, 30) (5, 20) (5, 20)`.",
            "Let `best[c]` be the top value with capacity `c` using the items considered so far. Add items one at a time.",
            "For item `(w, v)`: `best[c] = max(best[c], best[c - w] + v)`, looping `c` **downwards** so the item is used once.",
        ],
        approach="""
            Process items one by one and keep `best[c]` = the highest value achievable with total weight at most `c`
            using only the items processed so far. Initially everything is 0.

            When item `(w, v)` arrives, for each capacity `c ≥ w` there are two choices: leave the item out
            (`best[c]` stays) or pack it, which needs the best for the remaining capacity *without this item*:
            `best[c - w] + v`. Take the larger.

            The key detail is the loop direction. Going **from `W` down to `w`** means `best[c - w]` still holds the
            value from *before* this item, so the item is counted at most once. Going upwards would let it be
            reused — that solves the unbounded version instead.

            Time is **O(n · W)** and space **O(W)**. Greedy by value-to-weight ratio is the classic wrong answer for
            the 0/1 version: in the hint example it takes the 6-gram item first and can't fit both 5-gram items
            worth 40 together.
        """,
        complexity="O(n · W) time, O(W) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        n, cap = int(data[0]), int(data[1])
                        weights = [int(data[2 + 2 * i]) for i in range(n)]
                        values = [int(data[3 + 2 * i]) for i in range(n)]
                        print(best_value(weights, values, cap))


                    main()
                """,
                r"""
                    def best_value(weights: list[int], values: list[int], cap: int) -> int:
                        # Return the max total value of items (each used at most once) with total weight <= cap.
                        return 0
                """,
                r"""
                    def best_value(weights: list[int], values: list[int], cap: int) -> int:
                        best = [0] * (cap + 1)
                        for w, v in zip(weights, values):
                            for c in range(cap, w - 1, -1):
                                cand = best[c - w] + v
                                if cand > best[c]:
                                    best[c] = cand
                        return best[cap]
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
                        int n, cap;
                        cin >> n >> cap;
                        vector<int> weights(n);
                        vector<long long> values(n);
                        for (int i = 0; i < n; i++) cin >> weights[i] >> values[i];
                        cout << bestValue(weights, values, cap) << '\n';
                    }
                """,
                r"""
                    // Return the max total value of items (each used at most once) with total weight <= cap.
                    long long bestValue(const vector<int>& weights, const vector<long long>& values, int cap) {
                        return 0;
                    }
                """,
                r"""
                    long long bestValue(const vector<int>& weights, const vector<long long>& values, int cap) {
                        vector<long long> best(cap + 1, 0);
                        for (size_t i = 0; i < weights.size(); i++)
                            for (int c = cap; c >= weights[i]; c--)
                                best[c] = max(best[c], best[c - weights[i]] + values[i]);
                        return best[cap];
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
                            int n = nextInt();
                            int cap = nextInt();
                            int[] weights = new int[n];
                            long[] values = new long[n];
                            for (int i = 0; i < n; i++) {
                                weights[i] = nextInt();
                                values[i] = nextLong();
                            }
                            System.out.println(bestValue(weights, values, cap));
                        }
                    }
                """,
                r"""
                    // Return the max total value of items (each used at most once) with total weight <= cap.
                    static long bestValue(int[] weights, long[] values, int cap) {
                        return 0;
                    }
                """,
                r"""
                    static long bestValue(int[] weights, long[] values, int cap) {
                        long[] best = new long[cap + 1];
                        for (int i = 0; i < weights.length; i++)
                            for (int c = cap; c >= weights[i]; c--)
                                best[c] = Math.max(best[c], best[c - weights[i]] + values[i]);
                        return best[cap];
                    }
                """,
            ),
        ),
        tests=[
            "3 10\n6 30\n5 20\n5 20",
            "4 7\n3 25\n4 30\n2 12\n5 40",
            "1 5\n6 100",
            "1 6\n6 100",
            "2 3\n1 5\n1 5",
            "5 15\n11 9\n3 4\n2 3\n7 8\n4 5",
            "3 10000\n10000 1000000000\n5000 600000000\n5000 600000000",
            "6 20\n7 13\n9 17\n4 6\n8 15\n3 5\n6 11",
        ],
        big=_knap_big,
    ),
    # ------------------------------------------------------------ 4
    problem(
        id="sweet-boxes-fair-split",
        title="Split the sweet boxes fairly",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "knapsack", "bitmask"],
        related=["algo-dp-knapsack"],
        statement="""
            After Diwali, two cousins want to share `n` boxes of sweets. Box `i` holds `a[i]` pieces, and boxes
            can't be opened or split. Every box must go to one of the two cousins.

            Print `YES` if the boxes can be divided so that both cousins get **exactly the same number of pieces**,
            otherwise `NO`.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]`.",
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ n ≤ 200", "1 ≤ a[i] ≤ 500"],
        hints=[
            "If the total is odd, the answer is immediate.",
            "Otherwise you need a subset that sums to exactly `total / 2`. The other cousin gets the rest.",
            "Track which sums are reachable: `can[s] |= can[s - x]` for each box `x`, with `s` going **down**. A bitset does this as `bits |= bits << x`.",
        ],
        approach="""
            Let `T` be the total. Equal shares mean each cousin gets `T / 2`, so `T` must be even; if it's odd, print
            `NO`. Otherwise the question is: **is there a subset of boxes summing to `T / 2`?** (The remaining
            boxes then sum to `T / 2` too.)

            This is 0/1 subset sum. Keep a boolean array `can[0..T/2]` with `can[0] = true`. For each box `x`, for
            `s` from `T/2` down to `x`, set `can[s] = can[s] or can[s - x]`. The downward loop makes sure each box
            is used at most once. The answer is `can[T/2]`.

            That's **O(n · T)** time, with `T ≤ 10^5` here, and O(T) space. A neat speed-up stores `can` as bits:
            shifting the whole set left by `x` and OR-ing it in adds box `x` to every reachable sum at once
            (`bitset` in C++, a big integer in Python).

            Traps: looping `s` upwards (reuses a box), and trying all `2^n` subsets, which is hopeless for
            `n = 200`.
        """,
        complexity="O(n · T) time (T = total, faster with bitsets), O(T) space",
        **_langs(
            py=(
                PY_ARRAY.replace("print(solve(values))", 'print("YES" if solve(values) else "NO")'),
                r"""
                    def solve(values: list[int]) -> bool:
                        # Return True if the boxes can be split into two groups with equal sums.
                        return False
                """,
                r"""
                    def solve(values: list[int]) -> bool:
                        total = sum(values)
                        if total % 2:
                            return False
                        reachable = 1  # bit s is set when sum s is reachable
                        for x in values:
                            reachable |= reachable << x
                        return (reachable >> (total // 2)) & 1 == 1
                """,
            ),
            cpp=(
                CPP_ARRAY.replace("cout << solve(values) << '\\n';", "cout << (solve(values) ? \"YES\" : \"NO\") << '\\n';"),
                r"""
                    // Return true if the boxes can be split into two groups with equal sums.
                    bool solve(const vector<int>& values) {
                        return false;
                    }
                """,
                r"""
                    bool solve(const vector<int>& values) {
                        int total = accumulate(values.begin(), values.end(), 0);
                        if (total % 2) return false;
                        bitset<100001> reachable;
                        reachable[0] = 1;
                        for (int x : values) reachable |= reachable << x;
                        return reachable[total / 2];
                    }
                """,
            ),
            java=(
                JAVA_ARRAY.replace("System.out.println(solve(values));", 'System.out.println(solve(values) ? "YES" : "NO");'),
                r"""
                    // Return true if the boxes can be split into two groups with equal sums.
                    static boolean solve(int[] values) {
                        return false;
                    }
                """,
                r"""
                    static boolean solve(int[] values) {
                        int total = 0;
                        for (int x : values) total += x;
                        if (total % 2 != 0) return false;
                        int half = total / 2;
                        boolean[] can = new boolean[half + 1];
                        can[0] = true;
                        for (int x : values)
                            for (int s = half; s >= x; s--)
                                if (can[s - x]) can[s] = true;
                        return can[half];
                    }
                """,
            ),
        ),
        tests=[
            "5\n4 9 3 6 2",
            "4\n9 3 2 2",
            "1\n10",
            "2\n6 6",
            "3\n1 1 1",
            "4\n2 2 3 5",
            "6\n500 1 1 1 1 1",
            "6\n10 20 30 40 50 70",
            "7\n3 3 3 3 3 3 6",
            "8\n13 1 1 1 1 1 1 1",
        ],
        big=_split_big,
    ),
    # ------------------------------------------------------------ 5
    problem(
        id="longest-mirror-substring",
        title="Longest mirror stretch in a string",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings", "two-pointers"],
        related=["algo-dp-2d", "cp-str-palindromes"],
        statement="""
            A word puzzle magazine looks for the longest **contiguous** stretch of a string that reads the same
            forwards and backwards (a palindrome). In `bananas` that stretch is `anana`.

            Print the longest palindromic substring of `s`. If several have the same maximum length, print the one
            that starts **leftmost**.
        """,
        input_format="One line with the string `s` (lowercase letters).",
        output_format="Print the longest palindromic substring (leftmost on ties).",
        constraints=["1 ≤ |s| ≤ 1000"],
        hints=[
            "Checking every substring separately is `O(n³)`. A palindrome is built outward from its middle.",
            "There are `2n - 1` possible middles: each letter (odd length) and each gap between two letters (even length).",
            "From each middle, grow while the two ends match. Keep the longest seen, and only replace it when a new one is **strictly** longer.",
        ],
        approach="""
            Every palindrome has a centre: a single letter for odd lengths, or the gap between two equal letters for
            even lengths. From a centre, extend `lo` left and `hi` right while `s[lo] == s[hi]`; when it stops, the
            stretch between is the longest palindrome with that centre. Try all `2n - 1` centres and keep the
            longest.

            Correctness: the longest palindrome has some centre, and expanding from that centre finds it (a
            palindrome stays one when you trim both ends, so expansion never stops early).

            Each expansion is at most `O(n)`, so the total is **O(n²) time, O(1) extra space** — the same bound as the
            2D DP `pal[i][j] = s[i] == s[j] and pal[i+1][j-1]`, without its `n²` table.

            For the tie rule, scan centres from left to right and update only on a strictly longer palindrome: two
            palindromes of equal length have the same parity, and the one with the earlier centre starts earlier.
            (Manacher's algorithm does this in O(n), but it isn't needed here.)
        """,
        complexity="O(n²) time, O(1) extra space",
        **_langs(
            py=(
                PY_STR,
                r"""
                    def solve(s: str) -> str:
                        # Return the longest palindromic substring (leftmost on ties).
                        return s[:1]
                """,
                r"""
                    def solve(s: str) -> str:
                        n = len(s)
                        start, length = 0, 1
                        for centre in range(n):
                            for lo, hi in ((centre, centre), (centre, centre + 1)):
                                while lo >= 0 and hi < n and s[lo] == s[hi]:
                                    lo -= 1
                                    hi += 1
                                if hi - lo - 1 > length:
                                    start, length = lo + 1, hi - lo - 1
                        return s[start : start + length]
                """,
            ),
            cpp=(
                CPP_STR,
                r"""
                    // Return the longest palindromic substring (leftmost on ties).
                    string solve(const string& s) {
                        return s.substr(0, 1);
                    }
                """,
                r"""
                    string solve(const string& s) {
                        int n = s.size(), start = 0, length = 1;
                        for (int centre = 0; centre < n; centre++)
                            for (int odd = 1; odd >= 0; odd--) {
                                int lo = centre, hi = odd ? centre : centre + 1;
                                while (lo >= 0 && hi < n && s[lo] == s[hi]) lo--, hi++;
                                if (hi - lo - 1 > length) start = lo + 1, length = hi - lo - 1;
                            }
                        return s.substr(start, length);
                    }
                """,
            ),
            java=(
                JAVA_STR,
                r"""
                    // Return the longest palindromic substring (leftmost on ties).
                    static String solve(String s) {
                        return s.substring(0, 1);
                    }
                """,
                r"""
                    static String solve(String s) {
                        int n = s.length(), start = 0, length = 1;
                        for (int centre = 0; centre < n; centre++)
                            for (int odd = 1; odd >= 0; odd--) {
                                int lo = centre, hi = odd == 1 ? centre : centre + 1;
                                while (lo >= 0 && hi < n && s.charAt(lo) == s.charAt(hi)) {
                                    lo--;
                                    hi++;
                                }
                                if (hi - lo - 1 > length) {
                                    start = lo + 1;
                                    length = hi - lo - 1;
                                }
                            }
                        return s.substring(start, start + length);
                    }
                """,
            ),
        ),
        tests=[
            "bananas",
            "xyzzyabba",
            "q",
            "ab",
            "aa",
            "abcde",
            "malayalam",
            "noonracecar",
            "pqrsrqpxyx",
            "dccbccx",
        ],
        big=_pal_big,
    ),
    # ------------------------------------------------------------ 6
    problem(
        id="count-mirror-substrings",
        title="Count every mirror stretch",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings", "two-pointers"],
        related=["algo-dp-2d", "cp-str-palindromes"],
        statement="""
            Same magazine, harder puzzle: count **all** contiguous stretches of `s` that read the same forwards and
            backwards. Stretches at different positions count separately even if they spell the same thing, and
            every single letter counts as a palindrome.

            For `abba` the palindromic substrings are `a`, `b`, `b`, `a`, `bb` and `abba`, so the answer is `6`.
        """,
        input_format="One line with the string `s` (lowercase letters).",
        output_format="Print the number of palindromic substrings.",
        constraints=["1 ≤ |s| ≤ 1000"],
        hints=[
            "Generating every substring and testing it is `O(n³)`. Reuse work between related substrings.",
            "If `s[i..j]` is a palindrome, `s[i+1..j-1]` is too. So palindromes sharing a centre are nested.",
            "Expand from each of the `2n - 1` centres; every successful step of the expansion is one more palindrome.",
        ],
        approach="""
            Group palindromic substrings by their centre — a letter (odd length) or a gap between letters (even
            length). Around one centre, the palindromes are nested: if `s[lo..hi]` is a palindrome, so is
            `s[lo+1..hi-1]`. So expanding outward from the centre while `s[lo] == s[hi]` meets **exactly** the
            palindromes with that centre, one per successful step, and stops at the first mismatch, after which no
            longer one can exist.

            Summing the successful steps over all `2n - 1` centres counts every palindromic substring once, since
            each has a unique centre. The work equals `n` plus the answer, at most **O(n²) time, O(1) space**.

            An equivalent table method: `pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i+1][j-1])`, filled by
            increasing length, counting the true cells — also O(n²) but with O(n²) memory.

            The answer for `n = 1000` all-equal letters is `n(n+1)/2 = 500500`, so it fits in 32 bits here; a common
            slip is counting distinct strings instead of positions.
        """,
        complexity="O(n²) time, O(1) extra space",
        **_langs(
            py=(
                PY_STR,
                r"""
                    def solve(s: str) -> int:
                        # Return the number of palindromic substrings (by position).
                        return 0
                """,
                r"""
                    def solve(s: str) -> int:
                        n = len(s)
                        count = 0
                        for centre in range(n):
                            for lo, hi in ((centre, centre), (centre, centre + 1)):
                                while lo >= 0 and hi < n and s[lo] == s[hi]:
                                    count += 1
                                    lo -= 1
                                    hi += 1
                        return count
                """,
            ),
            cpp=(
                CPP_STR,
                r"""
                    // Return the number of palindromic substrings (by position).
                    long long solve(const string& s) {
                        return 0;
                    }
                """,
                r"""
                    long long solve(const string& s) {
                        int n = s.size();
                        long long count = 0;
                        for (int centre = 0; centre < n; centre++)
                            for (int odd = 1; odd >= 0; odd--) {
                                int lo = centre, hi = odd ? centre : centre + 1;
                                while (lo >= 0 && hi < n && s[lo] == s[hi]) count++, lo--, hi++;
                            }
                        return count;
                    }
                """,
            ),
            java=(
                JAVA_STR,
                r"""
                    // Return the number of palindromic substrings (by position).
                    static long solve(String s) {
                        return 0;
                    }
                """,
                r"""
                    static long solve(String s) {
                        int n = s.length();
                        long count = 0;
                        for (int centre = 0; centre < n; centre++)
                            for (int odd = 1; odd >= 0; odd--) {
                                int lo = centre, hi = odd == 1 ? centre : centre + 1;
                                while (lo >= 0 && hi < n && s.charAt(lo) == s.charAt(hi)) {
                                    count++;
                                    lo--;
                                    hi++;
                                }
                            }
                        return count;
                    }
                """,
            ),
        ),
        tests=["abba", "xyz", "k", "aaa", "ab", "level", "aabbaa", "abcbabcba", "mississippi", "racecarannakayak"],
        big=_count_pal_big,
    ),
    # ------------------------------------------------------------ 7
    problem(
        id="clay-pots-breaking-order",
        title="Best order to break the clay pots",
        difficulty="hard",
        track="dsa",
        patterns=["dp", "intervals"],
        related=["algo-dp-intervals"],
        statement="""
            At a village fair game, `n` clay pots stand in a row, and pot `i` has a number `p[i]` painted on it. You
            break the pots one at a time, in any order you like, until none are left.

            Breaking a pot scores `L × p × R`, where `p` is its number and `L` and `R` are the numbers on the nearest
            **still-standing** pots to its left and right. If there is no standing pot on a side, use `1` for that
            side. After a pot breaks, its two neighbours become next to each other.

            Print the highest total score you can get by choosing the best order.
        """,
        input_format="The first line has `n`. The second line has `n` integers `p[0] … p[n-1]`.",
        output_format="Print the maximum total score.",
        constraints=["1 ≤ n ≤ 200", "0 ≤ p[i] ≤ 100"],
        hints=[
            "Thinking about which pot breaks **first** is messy: its neighbours keep changing. Flip it: which pot breaks **last**?",
            "Add a pot worth `1` at each end. Inside a stretch between two fixed walls `l` and `r`, if pot `k` breaks last, its neighbours at that moment are exactly `l` and `r`.",
            "`best[l][r] = max over l < k < r of best[l][k] + best[k][r] + v[l]·v[k]·v[r]`, filled by increasing `r - l`.",
        ],
        approach="""
            Put a sentinel pot of value `1` at both ends, giving `v[0..n+1]`. Define `best[l][r]` as the top score
            for breaking every pot **strictly between** `l` and `r`, while `l` and `r` themselves stay standing.

            Choosing the first pot to break doesn't split the problem cleanly. Choosing the **last** pot `k` in
            `(l, r)` does: until `k` breaks, it separates the left part `(l, k)` from the right part `(k, r)`, so they
            are independent sub-problems, and when `k` finally breaks its neighbours are exactly `l` and `r`. So

            `best[l][r] = max over k of best[l][k] + best[k][r] + v[l]·v[k]·v[r]`, with `best[l][l+1] = 0`.

            Fill by increasing gap `r - l` so the smaller intervals are ready; the answer is `best[0][n+1]`. There
            are `O(n²)` intervals with `O(n)` choices each: **O(n³) time, O(n²) space**.

            Traps: greedy rules (break the smallest first, or the biggest last) fail, and the "first pot" recursion
            needs exponential state. Totals here stay below `2^31`, but 64-bit is a safe habit.
        """,
        complexity="O(n³) time, O(n²) space",
        **_langs(
            py=(
                PY_ARRAY,
                r"""
                    def solve(values: list[int]) -> int:
                        # Return the maximum total score for breaking all pots.
                        return 0
                """,
                r"""
                    def solve(values: list[int]) -> int:
                        v = [1] + values + [1]
                        m = len(v)
                        best = [[0] * m for _ in range(m)]
                        for gap in range(2, m):
                            for l in range(m - gap):
                                r = l + gap
                                row_l = best[l]
                                outer = v[l] * v[r]
                                top = 0
                                for k in range(l + 1, r):
                                    cand = row_l[k] + best[k][r] + outer * v[k]
                                    if cand > top:
                                        top = cand
                                row_l[r] = top
                        return best[0][m - 1]
                """,
            ),
            cpp=(
                CPP_ARRAY,
                r"""
                    // Return the maximum total score for breaking all pots.
                    long long solve(const vector<int>& values) {
                        return 0;
                    }
                """,
                r"""
                    long long solve(const vector<int>& values) {
                        vector<long long> v = {1};
                        for (int x : values) v.push_back(x);
                        v.push_back(1);
                        int m = v.size();
                        vector<vector<long long>> best(m, vector<long long>(m, 0));
                        for (int gap = 2; gap < m; gap++)
                            for (int l = 0; l + gap < m; l++) {
                                int r = l + gap;
                                long long top = 0;
                                for (int k = l + 1; k < r; k++)
                                    top = max(top, best[l][k] + best[k][r] + v[l] * v[k] * v[r]);
                                best[l][r] = top;
                            }
                        return best[0][m - 1];
                    }
                """,
            ),
            java=(
                JAVA_ARRAY,
                r"""
                    // Return the maximum total score for breaking all pots.
                    static long solve(int[] values) {
                        return 0;
                    }
                """,
                r"""
                    static long solve(int[] values) {
                        int m = values.length + 2;
                        long[] v = new long[m];
                        v[0] = 1;
                        v[m - 1] = 1;
                        for (int i = 0; i < values.length; i++) v[i + 1] = values[i];
                        long[][] best = new long[m][m];
                        for (int gap = 2; gap < m; gap++)
                            for (int l = 0; l + gap < m; l++) {
                                int r = l + gap;
                                long top = 0;
                                for (int k = l + 1; k < r; k++)
                                    top = Math.max(top, best[l][k] + best[k][r] + v[l] * v[k] * v[r]);
                                best[l][r] = top;
                            }
                        return best[0][m - 1];
                    }
                """,
            ),
        ),
        tests=[
            "3\n2 4 3",
            "4\n6 1 2 7",
            "1\n9",
            "2\n5 3",
            "3\n0 0 0",
            "5\n1 1 1 1 1",
            "4\n0 10 0 10",
            "6\n9 2 8 3 7 4",
            "8\n100 100 100 100 100 100 100 100",
        ],
        big=_pots_big,
    ),
    # ------------------------------------------------------------ 8
    problem(
        id="dot-star-pattern-full-match",
        title="Does the dot-star pattern match?",
        difficulty="hard",
        track="dsa",
        patterns=["dp", "strings"],
        related=["algo-dp-strings-hard"],
        statement="""
            A tiny search tool supports patterns made of lowercase letters and two special symbols:

            - `.` matches **any one** character;
            - `*` means "**zero or more** copies of the symbol just before it" (that symbol may be a letter or `.`).

            So `ch.i*` matches `chai`, `chaiii` and `cha` (zero `i`s), and `.*` matches anything. The pattern must
            match the **whole** text, not just part of it.

            Print `YES` if pattern `p` matches all of text `t`, otherwise `NO`.
        """,
        input_format="The first line has the text `t`. The second line has the pattern `p`.",
        output_format="Print `YES` or `NO`.",
        constraints=[
            "1 ≤ |t|, |p| ≤ 500",
            "`t` has lowercase letters; `p` has lowercase letters, `.` and `*`",
            "every `*` in `p` comes right after a letter or `.` (never first, never two in a row)",
        ],
        hints=[
            "Read the pattern as units: a single symbol, or a symbol followed by `*`. Look one character ahead to tell them apart.",
            "Let `M[i][j]` mean \"`t[i:]` matches `p[j:]`\". For a plain unit, the first characters must match and then move both forward.",
            "For a `x*` unit: either skip it (`M[i][j+2]`) or, if `t[i]` matches `x`, eat one character and stay on the unit (`M[i+1][j]`).",
        ],
        approach="""
            Let `M[i][j]` be true when the suffix `t[i:]` is fully matched by `p[j:]`. The base is `M[|t|][|p|] = true`
            (empty matches empty); any other `M[i][|p|]` is false.

            Let `first = i < |t| and p[j] in (t[i], '.')` — does the next text character fit the pattern symbol?

            - If `p[j+1]` is `*`, the unit `p[j]*` can match **zero** characters, giving `M[i][j+2]`, or **one more**
              character, giving `first and M[i+1][j]` (we stay on the same unit to allow more copies).
            - Otherwise `M[i][j] = first and M[i+1][j+1]`.

            Fill `i` from `|t|` down to 0 and `j` from `|p| - 1` down to 0 so every referenced cell is ready; the
            answer is `M[0][0]`. Note `i = |t|` still matters: `a*b*` matches the empty rest. That's
            **O(|t| · |p|) time and space** (two rows would also do).

            Traps: plain backtracking blows up exponentially on inputs like `aaaa…a` against `a*a*a*…b`; greedy
            "eat as many as possible" fails on `aaa` vs `a*a`; and forgetting that `*` can mean zero copies.
        """,
        complexity="O(|t| · |p|) time and space",
        **_langs(
            py=(
                PY_TWO.replace("print(solve(data[0], data[1]))", 'print("YES" if solve(data[0], data[1]) else "NO")'),
                r"""
                    def solve(t: str, p: str) -> bool:
                        # Return True if pattern p (with . and *) matches the whole of text t.
                        return False
                """,
                r"""
                    def solve(t: str, p: str) -> bool:
                        n, m = len(t), len(p)
                        match = [[False] * (m + 1) for _ in range(n + 1)]
                        match[n][m] = True
                        for i in range(n, -1, -1):
                            row, below = match[i], match[i + 1] if i < n else None
                            for j in range(m - 1, -1, -1):
                                first = i < n and (p[j] == t[i] or p[j] == ".")
                                if j + 1 < m and p[j + 1] == "*":
                                    row[j] = row[j + 2] or (first and below[j])
                                else:
                                    row[j] = first and below[j + 1]
                        return match[0][0]
                """,
            ),
            cpp=(
                CPP_TWO.replace("cout << solve(a, b) << '\\n';", "cout << (solve(a, b) ? \"YES\" : \"NO\") << '\\n';"),
                r"""
                    // Return true if pattern p (with . and *) matches the whole of text t.
                    bool solve(const string& t, const string& p) {
                        return false;
                    }
                """,
                r"""
                    bool solve(const string& t, const string& p) {
                        int n = t.size(), m = p.size();
                        vector<vector<char>> match(n + 2, vector<char>(m + 2, 0));
                        match[n][m] = 1;
                        for (int i = n; i >= 0; i--)
                            for (int j = m - 1; j >= 0; j--) {
                                bool first = i < n && (p[j] == t[i] || p[j] == '.');
                                if (j + 1 < m && p[j + 1] == '*')
                                    match[i][j] = match[i][j + 2] || (first && match[i + 1][j]);
                                else
                                    match[i][j] = first && match[i + 1][j + 1];
                            }
                        return match[0][0];
                    }
                """,
            ),
            java=(
                JAVA_TWO.replace("System.out.println(solve(a, b));", 'System.out.println(solve(a, b) ? "YES" : "NO");'),
                r"""
                    // Return true if pattern p (with . and *) matches the whole of text t.
                    static boolean solve(String t, String p) {
                        return false;
                    }
                """,
                r"""
                    static boolean solve(String t, String p) {
                        int n = t.length(), m = p.length();
                        boolean[][] match = new boolean[n + 2][m + 2];
                        match[n][m] = true;
                        for (int i = n; i >= 0; i--)
                            for (int j = m - 1; j >= 0; j--) {
                                boolean first = i < n && (p.charAt(j) == t.charAt(i) || p.charAt(j) == '.');
                                if (j + 1 < m && p.charAt(j + 1) == '*')
                                    match[i][j] = match[i][j + 2] || (first && match[i + 1][j]);
                                else
                                    match[i][j] = first && match[i + 1][j + 1];
                            }
                        return match[0][0];
                    }
                """,
            ),
        ),
        tests=[
            "chaiii\nch.i*",
            "chai\nc.a",
            "cha\nch.i*",
            "x\n.",
            "x\ny",
            "aaa\na*a",
            "abc\n.*",
            "abc\n.*d",
            "samosa\ns.*o.a",
            "bbbbc\nb*.c*d*",
            "mango\nm.n*go*",
            "kheer\nk.e*r",
        ],
        big=_regex_big,
    ),
    # ------------------------------------------------------------ 9
    problem(
        id="tea-estate-round-tour",
        title="Shortest round tour of the tea estates",
        difficulty="hard",
        track="dsa",
        patterns=["dp", "bitmask", "graphs"],
        related=["algo-dp-states", "cp-dp-bitmask"],
        statement="""
            An inspector based at estate `0` must visit all `n` tea estates in the hills and come back. The travel
            time from estate `i` to estate `j` is `d[i][j]` minutes. Hill roads are one-way in places, so `d[i][j]`
            and `d[j][i]` may differ.

            Find a route that starts at estate `0`, visits every other estate **exactly once**, and returns to
            estate `0`, with the smallest total travel time. Print that time. With one estate the answer is `0`.
        """,
        input_format="The first line has `n`. Each of the next `n` lines has `n` integers: row `i` is `d[i][0] … d[i][n-1]`.",
        output_format="Print the minimum total travel time of the round tour.",
        constraints=["1 ≤ n ≤ 13", "d[i][i] = 0", "1 ≤ d[i][j] ≤ 10^6 for i ≠ j"],
        hints=[
            "Trying every order is `(n-1)!` — about 479 million for `n = 13`. What does the future of a partial route actually depend on?",
            "Only on **which** estates are already visited and **where** you are now, not on the order you visited them.",
            "`dp[mask][last]` = shortest path from 0 visiting exactly `mask`, ending at `last`. Extend to an unvisited `next`; finish with `+ d[last][0]`.",
        ],
        approach="""
            This is the travelling salesman problem, solved exactly with **DP over subsets** (Held–Karp).

            Define `dp[mask][last]` as the shortest time of a path that starts at estate 0, visits exactly the set
            of estates in the bitmask `mask` (which always contains 0), and ends at `last`. Start with
            `dp[{0}][0] = 0`. From a state, move to any estate `next` not in `mask`:

            `dp[mask | 1<<next][next] = min(…, dp[mask][last] + d[last][next])`.

            The order of earlier visits doesn't matter for what comes next — only the set and the current position
            — which is why the states collapse from `n!` orders to `2^n · n`. Process masks in increasing numeric
            order: adding a bit makes the number bigger, so every state is final before it's extended.

            The answer is `min over last of dp[all][last] + d[last][0]` (for `n = 1`, just 0). There are `2^(n-1) · n`
            useful states and `n` moves each: **O(2^n · n²) time, O(2^n · n) space**.

            Traps: greedy "nearest unvisited estate" can be far from optimal, and with one-way roads you must use
            `d[last][next]`, not `d[next][last]`.
        """,
        complexity="O(2^n · n²) time, O(2^n · n) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        n = int(data[0])
                        nums = [int(x) for x in data[1 : 1 + n * n]]
                        dist = [nums[i * n : (i + 1) * n] for i in range(n)]
                        print(shortest_tour(dist))


                    main()
                """,
                r"""
                    def shortest_tour(dist: list[list[int]]) -> int:
                        # Return the minimum time of a tour from 0 through every estate once and back to 0.
                        return 0
                """,
                r"""
                    def shortest_tour(dist: list[list[int]]) -> int:
                        n = len(dist)
                        full = 1 << n
                        inf = float("inf")
                        dp = [[inf] * n for _ in range(full)]
                        dp[1][0] = 0
                        for mask in range(1, full, 2):  # masks that contain estate 0
                            row = dp[mask]
                            for last in range(n):
                                here = row[last]
                                if here == inf:
                                    continue
                                step = dist[last]
                                for nxt in range(1, n):
                                    if mask >> nxt & 1:
                                        continue
                                    cand = here + step[nxt]
                                    target = dp[mask | 1 << nxt]
                                    if cand < target[nxt]:
                                        target[nxt] = cand
                        return min(dp[full - 1][last] + dist[last][0] for last in range(n))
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
                        int n;
                        cin >> n;
                        vector<vector<long long>> dist(n, vector<long long>(n));
                        for (auto& row : dist)
                            for (auto& x : row) cin >> x;
                        cout << shortestTour(dist) << '\n';
                    }
                """,
                r"""
                    // Return the minimum time of a tour from 0 through every estate once and back to 0.
                    long long shortestTour(const vector<vector<long long>>& dist) {
                        return 0;
                    }
                """,
                r"""
                    long long shortestTour(const vector<vector<long long>>& dist) {
                        int n = dist.size(), full = 1 << n;
                        const long long INF = LLONG_MAX / 4;
                        vector<vector<long long>> dp(full, vector<long long>(n, INF));
                        dp[1][0] = 0;
                        for (int mask = 1; mask < full; mask += 2)
                            for (int last = 0; last < n; last++) {
                                long long here = dp[mask][last];
                                if (here == INF) continue;
                                for (int nxt = 1; nxt < n; nxt++) {
                                    if (mask >> nxt & 1) continue;
                                    long long& target = dp[mask | 1 << nxt][nxt];
                                    target = min(target, here + dist[last][nxt]);
                                }
                            }
                        long long best = INF;
                        for (int last = 0; last < n; last++) best = min(best, dp[full - 1][last] + dist[last][0]);
                        return best;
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
                            int n = nextInt();
                            long[][] dist = new long[n][n];
                            for (int i = 0; i < n; i++)
                                for (int j = 0; j < n; j++) dist[i][j] = nextLong();
                            System.out.println(shortestTour(dist));
                        }
                    }
                """,
                r"""
                    // Return the minimum time of a tour from 0 through every estate once and back to 0.
                    static long shortestTour(long[][] dist) {
                        return 0;
                    }
                """,
                r"""
                    static long shortestTour(long[][] dist) {
                        int n = dist.length, full = 1 << n;
                        final long INF = Long.MAX_VALUE / 4;
                        long[][] dp = new long[full][n];
                        for (long[] row : dp) Arrays.fill(row, INF);
                        dp[1][0] = 0;
                        for (int mask = 1; mask < full; mask += 2)
                            for (int last = 0; last < n; last++) {
                                long here = dp[mask][last];
                                if (here == INF) continue;
                                for (int nxt = 1; nxt < n; nxt++) {
                                    if ((mask >> nxt & 1) != 0) continue;
                                    int next = mask | 1 << nxt;
                                    dp[next][nxt] = Math.min(dp[next][nxt], here + dist[last][nxt]);
                                }
                            }
                        long best = INF;
                        for (int last = 0; last < n; last++) best = Math.min(best, dp[full - 1][last] + dist[last][0]);
                        return best;
                    }
                """,
            ),
        ),
        tests=[
            "4\n0 5 9 4\n5 0 3 8\n9 3 0 6\n4 8 6 0",
            "3\n0 1 50\n50 0 1\n1 50 0",
            "1\n0",
            "2\n0 7\n3 0",
            "3\n0 2 2\n2 0 2\n2 2 0",
            "5\n0 1 1 1 100\n1 0 1 1 100\n1 1 0 1 1\n1 1 1 0 100\n1 100 100 100 0",
            "4\n0 1000000 1000000 1000000\n1000000 0 1000000 1000000\n1000000 1000000 0 1000000\n1000000 1000000 1000000 0",
            "5\n0 3 8 2 7\n4 0 6 9 1\n5 2 0 7 3\n6 8 1 0 4\n2 5 9 3 0",
        ],
        big=_tour_big,
    ),
    # ------------------------------------------------------------ 10
    problem(
        id="solar-field-largest-square",
        title="Largest square for the solar panels",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "matrix"],
        related=["algo-dp-2d"],
        statement="""
            A farmer's field is mapped as an `r × c` grid. A cell marked `1` is flat ground and a cell marked `0` is
            rocky. A solar company wants to place one **square** block of panels, aligned with the grid, covering
            only flat cells.

            Print the **area** (number of cells) of the largest such square. If there is no flat cell, print `0`.
        """,
        input_format="The first line has `r` and `c`. Then `r` lines follow, each a string of `c` characters `0` or `1`.",
        output_format="Print the area of the largest all-`1` square.",
        constraints=["1 ≤ r, c ≤ 500"],
        hints=[
            "Fix the **bottom-right** corner of a square. How big can a square ending there be?",
            "A square of side `k` ending at `(i, j)` needs squares of side `k-1` ending at its top, left and top-left neighbours.",
            "`side[i][j] = 1 + min(side[i-1][j], side[i][j-1], side[i-1][j-1])` for a `1` cell, else 0. Print the max side squared.",
        ],
        approach="""
            Let `side[i][j]` be the side of the largest all-`1` square whose **bottom-right corner** is `(i, j)`. A
            `0` cell gives 0. For a `1` cell,

            `side[i][j] = 1 + min(side[i-1][j], side[i][j-1], side[i-1][j-1])` (outside the grid counts as 0).

            Why: a square of side `k` at `(i, j)` contains squares of side `k-1` ending at the cell above, the cell to
            the left and the diagonal cell, so each of those is at least `k-1`. Conversely, if all three are at least
            `k-1`, their three squares plus the cell itself cover the full `k × k` square. So the minimum of the
            three, plus one, is exactly right.

            Fill row by row and track the largest side; print its square. That's **O(r · c) time**, and with one
            row plus a saved diagonal, **O(c) space**.

            Traps: printing the side instead of the area, and growing squares cell by cell from every corner, which
            is `O((rc)·min(r,c)²)` and far too slow on a 500 × 500 field.
        """,
        complexity="O(r · c) time, O(c) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        r = int(data[0])
                        grid = data[2 : 2 + r]
                        print(largest_square_area(grid))


                    main()
                """,
                r"""
                    def largest_square_area(grid: list[str]) -> int:
                        # Return the area of the largest square made only of '1' cells.
                        return 0
                """,
                r"""
                    def largest_square_area(grid: list[str]) -> int:
                        c = len(grid[0])
                        side = [0] * (c + 1)  # side[j + 1] is the cell in column j; side[0] stays 0
                        biggest = 0
                        for line in grid:
                            diag = 0  # value of the top-left neighbour from the previous row
                            for j in range(c):
                                above = side[j + 1]
                                if line[j] == "1":
                                    cur = 1 + min(above, side[j], diag)
                                    if cur > biggest:
                                        biggest = cur
                                else:
                                    cur = 0
                                side[j + 1] = cur
                                diag = above
                        return biggest * biggest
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
                        vector<string> grid(r);
                        for (auto& line : grid) cin >> line;
                        cout << largestSquareArea(grid) << '\n';
                    }
                """,
                r"""
                    // Return the area of the largest square made only of '1' cells.
                    long long largestSquareArea(const vector<string>& grid) {
                        return 0;
                    }
                """,
                r"""
                    long long largestSquareArea(const vector<string>& grid) {
                        int c = grid[0].size();
                        vector<int> side(c + 1, 0);  // side[j + 1] is the cell in column j
                        int biggest = 0;
                        for (const string& line : grid) {
                            int diag = 0;
                            for (int j = 0; j < c; j++) {
                                int above = side[j + 1];
                                side[j + 1] = line[j] == '1' ? 1 + min({above, side[j], diag}) : 0;
                                biggest = max(biggest, side[j + 1]);
                                diag = above;
                            }
                        }
                        return 1LL * biggest * biggest;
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
                            String[] grid = new String[r];
                            for (int i = 0; i < r; i++) grid[i] = next();
                            System.out.println(largestSquareArea(grid));
                        }
                    }
                """,
                r"""
                    // Return the area of the largest square made only of '1' cells.
                    static long largestSquareArea(String[] grid) {
                        return 0;
                    }
                """,
                r"""
                    static long largestSquareArea(String[] grid) {
                        int c = grid[0].length();
                        int[] side = new int[c + 1]; // side[j + 1] is the cell in column j
                        int biggest = 0;
                        for (String line : grid) {
                            int diag = 0;
                            for (int j = 0; j < c; j++) {
                                int above = side[j + 1];
                                side[j + 1] = line.charAt(j) == '1' ? 1 + Math.min(above, Math.min(side[j], diag)) : 0;
                                biggest = Math.max(biggest, side[j + 1]);
                                diag = above;
                            }
                        }
                        return (long) biggest * biggest;
                    }
                """,
            ),
        ),
        tests=[
            "4 5\n01110\n11111\n01111\n00111",
            "3 3\n101\n010\n101",
            "1 1\n0",
            "1 1\n1",
            "2 2\n11\n11",
            "1 6\n111111",
            "3 4\n0000\n0000\n0000",
            "5 5\n11111\n11111\n11011\n11111\n11111",
            "4 6\n111000\n111111\n111111\n000111",
        ],
        big=_square_big,
    ),
]

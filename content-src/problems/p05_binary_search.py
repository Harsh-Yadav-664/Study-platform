"""Binary search: original problems for the LogicForge problem bank."""
from __future__ import annotations

import random
import textwrap

from plib import code, problem

# Java programs below share this small whitespace token reader.
JREADER = r"""
static String[] tok;
static int tp = 0;

static void readAll() throws IOException {
    String all = new String(System.in.readAllBytes()).trim();
    tok = all.isEmpty() ? new String[0] : all.split("\\s+");
}

static String next() { return tok[tp++]; }
static int nextInt() { return Integer.parseInt(tok[tp++]); }
static long nextLong() { return Long.parseLong(tok[tp++]); }
"""

_INDENT = {"python": "", "cpp": "", "java": "    "}


def _prog(template: str, func: str, indent: str) -> str:
    t = code(template)
    t = t.replace("    @@READER@@\n", textwrap.indent(code(JREADER), "    "))
    key = indent + "@@FUNC@@\n"
    assert key in t, "template needs an @@FUNC@@ line"
    return t.replace(key, textwrap.indent(code(func), indent))


def P(tpl: dict, stub: dict, sol: dict, **kw) -> dict:
    starter = {k: _prog(tpl[k], stub[k], _INDENT[k]) for k in tpl}
    solution = {k: _prog(tpl[k], sol[k], _INDENT[k]) for k in tpl}
    return problem(starter=starter, solution=solution, track="dsa", **kw)


# ---------------------------------------------------------------- big inputs (fixed seeds)

def _firstlast_big():
    rnd = random.Random(501)
    n = q = 20_000
    a = sorted(rnd.randint(0, 30_000) for _ in range(n))
    qs = [rnd.randint(-5, 30_005) for _ in range(q)]
    b = [7] * n
    qs2 = [7 if i % 2 else rnd.randint(0, 9) for i in range(q)]
    return [
        f"{n} {q}\n{' '.join(map(str, a))}\n{' '.join(map(str, qs))}",
        f"{n} {q}\n{' '.join(map(str, b))}\n{' '.join(map(str, qs2))}",
    ]


def _rotated_big():
    rnd = random.Random(502)
    n = q = 20_000
    a = sorted(rnd.sample(range(-999_999, 999_999), n))
    r = rnd.randint(0, n - 1)
    a = a[r:] + a[:r]
    qs = [rnd.choice(a) if rnd.random() < 0.6 else rnd.randint(-999_999, 999_999) for _ in range(q)]
    return [f"{n} {q}\n{' '.join(map(str, a))}\n{' '.join(map(str, qs))}"]


def _minrot_big():
    rnd = random.Random(503)
    n = 40_000
    a = sorted(rnd.sample(range(0, 999_999), n))
    r = 1
    return [f"{n}\n{' '.join(map(str, a[r:] + a[:r]))}", f"{n}\n{' '.join(map(str, a))}"]


def _sqrt_big():
    rnd = random.Random(504)
    xs = [rnd.randint(0, 10**18) for _ in range(9000)]
    for r in (10**9, 10**9 - 1, 123456789):
        xs += [r * r, r * r - 1, r * r + 1]
    xs += [10**18, 0, 1, 2, 3, 4]
    return [f"{len(xs)}\n" + "\n".join(map(str, xs))]


def _copier_big():
    rnd = random.Random(505)
    n = 20_000
    a = [rnd.randint(1, 10**9) for _ in range(n)]
    b = [10**9] * n
    return [f"{n} {n + 7}\n{' '.join(map(str, a))}", f"{n} 1000000000\n{' '.join(map(str, b))}"]


def _truck_big():
    rnd = random.Random(506)
    n = 40_000
    a = [rnd.randint(1, 100_000) for _ in range(n)]
    return [f"{n} 37\n{' '.join(map(str, a))}", f"{n} {n - 3}\n{' '.join(map(str, a))}"]


def _peak_big():
    rnd = random.Random(507)
    n = 40_000
    vals = sorted(rnd.sample(range(-10**6, 10**6), n))
    p = 31_337
    left = sorted(vals[: p])
    right = sorted(vals[p:], reverse=True)
    # right[0] is the largest overall, so the peak is at index p.
    return [f"{n}\n{' '.join(map(str, left + right))}", f"{n}\n{' '.join(map(str, vals))}"]


def _grid_big():
    rnd = random.Random(508)
    r, c = 100, 200
    flat = sorted(rnd.sample(range(-10**6, 10**6), r * c))
    rows = "\n".join(" ".join(map(str, flat[i * c : (i + 1) * c])) for i in range(r))
    q = 20_000
    qs = [rnd.choice(flat) if rnd.random() < 0.5 else rnd.randint(-10**6, 10**6) for _ in range(q)]
    return [f"{r} {c} {q}\n{rows}\n{' '.join(map(str, qs))}"]


def _median_big():
    rnd = random.Random(509)
    a = sorted(rnd.randint(-10**6, 10**6) for _ in range(20_000))
    b = sorted(rnd.randint(-10**6, 10**6) for _ in range(19_999))
    c = sorted(rnd.randint(0, 10**6) for _ in range(30_000))
    return [
        f"{len(a)}\n{' '.join(map(str, a))}\n{len(b)}\n{' '.join(map(str, b))}",
        f"{len(c)}\n{' '.join(map(str, c))}\n1\n-5",
    ]


def _kth_big():
    rnd = random.Random(510)
    n = 200
    g = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            base = max(g[i - 1][j] if i else -50_000, g[i][j - 1] if j else -50_000)
            g[i][j] = base + rnd.randint(0, 3)
    rows = "\n".join(" ".join(map(str, row)) for row in g)
    return [f"{n} 23456\n{rows}", f"{n} {n * n}\n{rows}"]


PROBLEMS = [
    # ------------------------------------------------------------------ 1
    P(
        id="first-and-last-spot-of-value",
        title="First and last spot of a value",
        difficulty="easy",
        patterns=["binary-search", "arrays"],
        related=["algo-bs-basics"],
        statement="""
            A school keeps the marks of `n` students sorted from lowest to highest (marks can repeat). Teachers send
            `q` questions; each asks about one mark `x`: "at which positions does `x` appear?"

            For every query, print the **first** and **last** 0-based position of `x` in the sorted list, or `-1 -1`
            if no student got that mark.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has the `n` sorted marks. The third line has the `q`
            query values.
        """,
        output_format="For each query, print the first and last position on its own line, separated by a space.",
        constraints=["1 ≤ n, q ≤ 2·10^4", "-10^9 ≤ mark, x ≤ 10^9", "the marks are in non-decreasing order"],
        hints=[
            "Scanning the list for every query costs O(n·q). The list is sorted: use that.",
            "Find the first position whose value is `≥ x`. Is it really `x`?",
            "Two binary searches: first index with value `≥ x`, and first index with value `> x`. The last spot is the second minus one.",
        ],
        approach="""
            In a sorted list all copies of `x` sit in one block. Two **binary searches** find its edges:

            - `lo` = the first index with `a[i] ≥ x` (a "lower bound"),
            - `hi` = the first index with `a[i] > x` (an "upper bound").

            If `lo == n` or `a[lo] != x`, the value is missing: print `-1 -1`. Otherwise the block is `lo .. hi-1`.

            Write both searches with the same half-open loop: keep `[left, right)`, look at `mid`, and move `left`
            to `mid + 1` when the condition is false, otherwise `right` to `mid`. The loop ends when they meet, and
            that meeting point is the answer. Each query costs **O(log n)**, so all queries cost **O(q log n)**. The
            common trap is stopping at the first `mid` that equals `x`: that finds *some* copy, not the first or last,
            and walking outward from it is O(n) when everything is equal.
        """,
        complexity="O((n + q) + q log n) time, O(1) extra space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    out = []
                    for x in data[2 + n : 2 + n + q]:
                        first, last = first_last(a, int(x))
                        out.append(f"{first} {last}")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    string out;
                    while (q--) {
                        long long x;
                        cin >> x;
                        auto [first, last] = firstLast(a, x);
                        out += to_string(first) + ' ' + to_string(last) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int q = nextInt();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = nextLong();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            int[] r = firstLast(a, nextLong());
                            sb.append(r[0]).append(' ').append(r[1]).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def first_last(a: list[int], x: int) -> tuple[int, int]:
                    # Return (first, last) positions of x in the sorted list a, or (-1, -1) if x is missing.
                    return (-1, -1)
            """,
            "cpp": r"""
                // Return {first, last} positions of x in the sorted list a, or {-1, -1} if x is missing.
                pair<int, int> firstLast(const vector<long long>& a, long long x) {
                    return {-1, -1};
                }
            """,
            "java": r"""
                // Return {first, last} positions of x in the sorted list a, or {-1, -1} if x is missing.
                static int[] firstLast(long[] a, long x) {
                    return new int[] {-1, -1};
                }
            """,
        },
        sol={
            "python": r"""
                def first_last(a: list[int], x: int) -> tuple[int, int]:
                    def first_index(pred_strict: bool) -> int:
                        # first i with a[i] >= x (or a[i] > x when pred_strict)
                        lo, hi = 0, len(a)
                        while lo < hi:
                            mid = (lo + hi) // 2
                            if a[mid] < x or (pred_strict and a[mid] == x):
                                lo = mid + 1
                            else:
                                hi = mid
                        return lo

                    first = first_index(False)
                    if first == len(a) or a[first] != x:
                        return (-1, -1)
                    return (first, first_index(True) - 1)
            """,
            "cpp": r"""
                pair<int, int> firstLast(const vector<long long>& a, long long x) {
                    auto lo = lower_bound(a.begin(), a.end(), x);
                    if (lo == a.end() || *lo != x) return {-1, -1};
                    auto hi = upper_bound(lo, a.end(), x);
                    return {int(lo - a.begin()), int(hi - a.begin()) - 1};
                }
            """,
            "java": r"""
                static int bound(long[] a, long x, boolean strict) {
                    int lo = 0, hi = a.length;
                    while (lo < hi) {
                        int mid = (lo + hi) >>> 1;
                        if (a[mid] < x || (strict && a[mid] == x)) lo = mid + 1;
                        else hi = mid;
                    }
                    return lo;
                }

                static int[] firstLast(long[] a, long x) {
                    int first = bound(a, x, false);
                    if (first == a.length || a[first] != x) return new int[] {-1, -1};
                    return new int[] {first, bound(a, x, true) - 1};
                }
            """,
        },
        tests=[
            "8 4\n35 40 40 40 52 61 61 90\n40 61 50 90",
            "3 3\n7 7 7\n7 6 8",
            "1 2\n5\n5 4",
            "5 3\n-10 -10 0 3 3\n-10 3 -11",
            "6 2\n1 2 3 4 5 6\n1 6",
            "4 2\n-1000000000 0 0 1000000000\n1000000000 -1000000000",
            "7 3\n2 2 2 2 2 2 3\n2 3 1",
            "5 5\n10 20 20 30 30\n30 20 10 25 35",
        ],
        big=_firstlast_big,
    ),
    # ------------------------------------------------------------------ 2
    P(
        id="find-in-rotated-sorted-list",
        title="Search a sorted list that was rotated",
        difficulty="medium",
        patterns=["binary-search"],
        related=["algo-bs-variants", "algo-bs-basics"],
        statement="""
            A railway station keeps its train numbers in increasing order, all different. During a software update the
            list was **rotated**: some leading part was cut off and moved to the end, so `[3, 8, 15, 21, 40]` might now
            read `[21, 40, 3, 8, 15]`. The rotation amount is unknown (it may be zero).

            Answer `q` queries: for each train number `x`, print its 0-based index in the rotated list, or `-1` if it
            is not there.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has the `n` rotated values. The third line has the `q`
            queries.
        """,
        output_format="For each query print the index (or `-1`) on its own line.",
        constraints=["1 ≤ n, q ≤ 2·10^4", "all values are distinct", "-10^9 ≤ value, x ≤ 10^9"],
        hints=[
            "Split the list at any middle point. At least one of the two halves is perfectly sorted.",
            "You can tell which half is sorted by comparing `a[lo]` with `a[mid]`.",
            "If the sorted half's range contains `x`, search there; otherwise search the other half.",
        ],
        approach="""
            Do an ordinary binary search on `[lo, hi]`, but decide the direction with one extra observation: **one of
            the halves around `mid` is always sorted**.

            - If `a[mid] == x`, done.
            - If `a[lo] ≤ a[mid]`, the left half `lo..mid` is sorted. If `a[lo] ≤ x < a[mid]`, `x` can only be there:
              `hi = mid - 1`. Otherwise `lo = mid + 1`.
            - Otherwise the right half `mid..hi` is sorted. If `a[mid] < x ≤ a[hi]`, go right; otherwise go left.

            We only ever discard a half that cannot contain `x`, because for a sorted range we can test membership
            from its two ends. Each step halves the range: **O(log n) per query**, O(q log n) total, O(1) extra
            space. Traps: using `<` instead of `≤` in `a[lo] ≤ a[mid]` (it breaks when `lo == mid`), and testing the
            range of the wrong half.
        """,
        complexity="O(log n) per query",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    print("\n".join(str(find_index(a, int(x))) for x in data[2 + n : 2 + n + q]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    string out;
                    while (q--) {
                        long long x;
                        cin >> x;
                        out += to_string(findIndex(a, x)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int q = nextInt();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = nextLong();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(findIndex(a, nextLong())).append('\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def find_index(a: list[int], x: int) -> int:
                    # Return the index of x in the rotated sorted list a, or -1.
                    return -1
            """,
            "cpp": r"""
                // Return the index of x in the rotated sorted list a, or -1.
                int findIndex(const vector<long long>& a, long long x) {
                    return -1;
                }
            """,
            "java": r"""
                // Return the index of x in the rotated sorted list a, or -1.
                static int findIndex(long[] a, long x) {
                    return -1;
                }
            """,
        },
        sol={
            "python": r"""
                def find_index(a: list[int], x: int) -> int:
                    lo, hi = 0, len(a) - 1
                    while lo <= hi:
                        mid = (lo + hi) // 2
                        if a[mid] == x:
                            return mid
                        if a[lo] <= a[mid]:  # left half is sorted
                            if a[lo] <= x < a[mid]:
                                hi = mid - 1
                            else:
                                lo = mid + 1
                        else:  # right half is sorted
                            if a[mid] < x <= a[hi]:
                                lo = mid + 1
                            else:
                                hi = mid - 1
                    return -1
            """,
            "cpp": r"""
                int findIndex(const vector<long long>& a, long long x) {
                    int lo = 0, hi = (int)a.size() - 1;
                    while (lo <= hi) {
                        int mid = lo + (hi - lo) / 2;
                        if (a[mid] == x) return mid;
                        if (a[lo] <= a[mid]) {
                            if (a[lo] <= x && x < a[mid]) hi = mid - 1;
                            else lo = mid + 1;
                        } else {
                            if (a[mid] < x && x <= a[hi]) lo = mid + 1;
                            else hi = mid - 1;
                        }
                    }
                    return -1;
                }
            """,
            "java": r"""
                static int findIndex(long[] a, long x) {
                    int lo = 0, hi = a.length - 1;
                    while (lo <= hi) {
                        int mid = (lo + hi) >>> 1;
                        if (a[mid] == x) return mid;
                        if (a[lo] <= a[mid]) {
                            if (a[lo] <= x && x < a[mid]) hi = mid - 1;
                            else lo = mid + 1;
                        } else {
                            if (a[mid] < x && x <= a[hi]) lo = mid + 1;
                            else hi = mid - 1;
                        }
                    }
                    return -1;
                }
            """,
        },
        tests=[
            "5 4\n21 40 3 8 15\n8 40 21 10",
            "6 3\n1 4 9 16 25 36\n25 1 2",
            "1 2\n-3\n-3 3",
            "2 3\n9 2\n2 9 5",
            "7 7\n50 60 70 -20 0 10 30\n50 60 70 -20 0 10 30",
            "7 4\n70 -20 0 10 30 50 60\n55 -21 71 60",
            "4 2\n-1000000000 -5 999999999 1000000000\n1000000000 -1000000000",
            "5 3\n2 3 4 5 1\n1 5 6",
        ],
        big=_rotated_big,
    ),
    # ------------------------------------------------------------------ 3
    P(
        id="start-of-rotated-timetable",
        title="Where does the rotated timetable start?",
        difficulty="medium",
        patterns=["binary-search"],
        related=["algo-bs-variants"],
        statement="""
            A bus depot prints its departure times (minutes after midnight, all different) in increasing order, but
            the display board scrolled: it now starts somewhere in the middle and wraps around, for example
            `[610, 725, 840, 95, 300]`.

            Print the 0-based index of the **earliest** departure on the board. That index is also how far the
            board scrolled.
        """,
        input_format="The first line has `n`. The second line has the `n` values on the board.",
        output_format="Print the index of the smallest value.",
        constraints=["1 ≤ n ≤ 4·10^4", "all values are distinct", "0 ≤ value ≤ 10^9", "the board is a rotation of a sorted list"],
        hints=[
            "A plain scan is O(n). Can you throw away half of the board after one comparison?",
            "Compare the middle value with the **last** value on the board.",
            "If `a[mid] > a[hi]`, the drop (and the minimum) is to the right of `mid`; otherwise it is at `mid` or to its left.",
        ],
        approach="""
            The board is two increasing runs, and the minimum is the first element of the second run. Binary search
            on `[lo, hi]` while `lo < hi`, comparing `a[mid]` with `a[hi]`:

            - `a[mid] > a[hi]`: there is a drop somewhere after `mid`, so the minimum is in `mid+1..hi`: set
              `lo = mid + 1`.
            - otherwise `mid..hi` is increasing, so the minimum is at `mid` or before it: set `hi = mid` (keep `mid`,
              it might be the answer).

            When `lo == hi` that index holds the minimum. The invariant "the minimum lies in `lo..hi`" holds after
            every step, and the range shrinks each time, so the loop ends. **O(log n) time, O(1) space.** Traps:
            comparing with `a[lo]` instead of `a[hi]` (it fails on a board with no rotation), and writing
            `hi = mid - 1`, which can skip the answer.
        """,
        complexity="O(log n) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(start_index([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    cout << startIndex(a) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = nextLong();
                        System.out.println(startIndex(a));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def start_index(a: list[int]) -> int:
                    # Return the index of the smallest value in the rotated sorted list.
                    return 0
            """,
            "cpp": r"""
                // Return the index of the smallest value in the rotated sorted list.
                int startIndex(const vector<long long>& a) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the index of the smallest value in the rotated sorted list.
                static int startIndex(long[] a) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def start_index(a: list[int]) -> int:
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] > a[hi]:
                            lo = mid + 1
                        else:
                            hi = mid
                    return lo
            """,
            "cpp": r"""
                int startIndex(const vector<long long>& a) {
                    int lo = 0, hi = (int)a.size() - 1;
                    while (lo < hi) {
                        int mid = lo + (hi - lo) / 2;
                        if (a[mid] > a[hi]) lo = mid + 1;
                        else hi = mid;
                    }
                    return lo;
                }
            """,
            "java": r"""
                static int startIndex(long[] a) {
                    int lo = 0, hi = a.length - 1;
                    while (lo < hi) {
                        int mid = (lo + hi) >>> 1;
                        if (a[mid] > a[hi]) lo = mid + 1;
                        else hi = mid;
                    }
                    return lo;
                }
            """,
        },
        tests=[
            "5\n610 725 840 95 300",
            "4\n10 20 30 40",
            "1\n500",
            "2\n9 4",
            "2\n4 9",
            "6\n60 5 10 20 30 50",
            "6\n10 20 30 40 50 1",
            "7\n400 500 600 700 100 200 300",
            "3\n1000000000 0 7",
        ],
        big=_minrot_big,
    ),
    # ------------------------------------------------------------------ 4
    P(
        id="whole-number-square-root",
        title="Whole-number square root",
        difficulty="easy",
        patterns=["binary-search", "math"],
        related=["algo-bs-answer", "algo-bs-basics"],
        statement="""
            A tile shop sells square floors. A customer brings `x` tiles and wants the **largest square floor** they can
            lay, so the shop needs the largest whole number `s` with `s × s ≤ x`.

            Answer `q` such questions. Don't rely on floating-point square roots: for numbers this large they can be
            off by one.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has one integer `x`.",
        output_format="For each `x`, print the largest `s` with `s·s ≤ x`, on its own line.",
        constraints=["1 ≤ q ≤ 10^4", "0 ≤ x ≤ 10^18"],
        hints=[
            "If `s` works, every smaller number works too. That shape is what binary search needs.",
            "The answer is between 0 and 10^9. Check the middle: is `mid · mid ≤ x`?",
            "Keep the last `mid` that worked. In C++ and Java `mid·mid` fits in 64 bits as long as `mid ≤ 10^9 + 1`.",
        ],
        approach="""
            The condition "`s·s ≤ x`" is true for all `s` up to the answer and false after it: a **monotone predicate**.
            Binary search for its last true value in `[0, 10^9]`:

            - look at `mid`; if `mid·mid ≤ x`, the answer is at least `mid`: record it and search above,
            - otherwise search below.

            About 30 steps per query: **O(log x)**, O(1) space.

            Why not `sqrt(x)` from the maths library? A `double` has 53 bits of precision, so for `x` near `10^18` the
            result can round up and give, for example, `10^9` for `10^18 - 1`. Integer binary search is exact. Keep the
            search bound small (`10^9 + 1` is enough) so that `mid·mid` never overflows 64-bit integers in C++ and
            Java. (Python's `math.isqrt` does this exactly too, but the point here is to build it.)
        """,
        complexity="O(log x) per query",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    print("\n".join(str(floor_sqrt(int(x))) for x in data[1 : 1 + q]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    string out;
                    while (q--) {
                        long long x;
                        cin >> x;
                        out += to_string(floorSqrt(x)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(floorSqrt(nextLong())).append('\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def floor_sqrt(x: int) -> int:
                    # Return the largest s with s * s <= x.
                    return 0
            """,
            "cpp": r"""
                // Return the largest s with s * s <= x.
                long long floorSqrt(long long x) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the largest s with s * s <= x.
                static long floorSqrt(long x) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def floor_sqrt(x: int) -> int:
                    lo, hi, best = 0, 10**9 + 1, 0
                    while lo <= hi:
                        mid = (lo + hi) // 2
                        if mid * mid <= x:
                            best = mid
                            lo = mid + 1
                        else:
                            hi = mid - 1
                    return best
            """,
            "cpp": r"""
                long long floorSqrt(long long x) {
                    long long lo = 0, hi = 1000000001LL, best = 0;
                    while (lo <= hi) {
                        long long mid = lo + (hi - lo) / 2;
                        if (mid * mid <= x) {
                            best = mid;
                            lo = mid + 1;
                        } else {
                            hi = mid - 1;
                        }
                    }
                    return best;
                }
            """,
            "java": r"""
                static long floorSqrt(long x) {
                    long lo = 0, hi = 1000000001L, best = 0;
                    while (lo <= hi) {
                        long mid = (lo + hi) >>> 1;
                        if (mid * mid <= x) {
                            best = mid;
                            lo = mid + 1;
                        } else {
                            hi = mid - 1;
                        }
                    }
                    return best;
                }
            """,
        },
        tests=[
            "4\n50\n49\n48\n1",
            "3\n0\n2\n1000000000000000000",
            "1\n3",
            "2\n999999999999999999\n999999998000000001",
            "5\n15\n16\n17\n24\n25",
            "3\n15241578750190521\n15241578750190520\n15241578750190522",
            "2\n100000000000000000\n1000000",
            "1\n4",
        ],
        big=_sqrt_big,
    ),
    # ------------------------------------------------------------------ 5
    P(
        id="slowest-copier-speed-to-finish",
        title="Slowest photocopier speed that meets the deadline",
        difficulty="medium",
        patterns=["binary-search"],
        related=["algo-bs-answer"],
        statement="""
            A college print shop has `n` stacks of pages to photocopy before the exam in `h` hours; stack `i` has
            `p[i]` pages. The copier runs at a fixed speed of `k` pages per hour. Each hour it works on **one** stack:
            it copies `k` pages of it, or the rest of the stack if fewer are left (and then idles for the rest of
            that hour).

            Running fast wears the machine out, so find the **smallest whole-number speed `k`** that finishes all
            stacks within `h` hours.
        """,
        input_format="The first line has `n` and `h`. The second line has the `n` page counts.",
        output_format="Print the smallest speed `k`.",
        constraints=["1 ≤ n ≤ 2·10^4", "n ≤ h ≤ 10^9", "1 ≤ p[i] ≤ 10^9"],
        hints=[
            "For a fixed speed `k`, how many hours does stack `i` take?",
            "If speed `k` is fast enough, so is every faster speed. Search over `k`, not over the stacks.",
            "Binary search `k` in `[1, max(p)]`; the hours needed are the sum of `ceil(p[i] / k)`. Watch for overflow in that sum.",
        ],
        approach="""
            For a speed `k`, stack `i` takes `ceil(p[i] / k)` hours, so the total is `T(k) = Σ ceil(p[i] / k)`.
            `T(k)` only goes down as `k` grows, so "`T(k) ≤ h`" is false for small `k` and true from some point on.
            **Binary search on the answer** finds that first true `k`.

            The search range is `[1, max(p)]`: at speed `max(p)` every stack takes one hour, and `h ≥ n` makes that
            enough. Test `mid`; if `T(mid) ≤ h`, keep it as a candidate and search lower (`hi = mid`), else
            `lo = mid + 1`.

            Each test is O(n) and there are about 30 tests: **O(n log max p)** time, O(1) extra space. Traps: computing
            `ceil` with floating point (use `(p + k - 1) / k`), and overflow. `T(1)` can reach `2·10^13`, so sum it in
            64 bits in C++ and Java.
        """,
        complexity="O(n log max p) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, h = int(data[0]), int(data[1])
                    print(min_speed([int(x) for x in data[2 : 2 + n]], h))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long h;
                    cin >> n >> h;
                    vector<long long> p(n);
                    for (auto& x : p) cin >> x;
                    cout << minSpeed(p, h) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        long h = nextLong();
                        long[] p = new long[n];
                        for (int i = 0; i < n; i++) p[i] = nextLong();
                        System.out.println(minSpeed(p, h));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def min_speed(p: list[int], h: int) -> int:
                    # Return the smallest pages-per-hour speed that copies every stack within h hours.
                    return 0
            """,
            "cpp": r"""
                // Return the smallest pages-per-hour speed that copies every stack within h hours.
                long long minSpeed(const vector<long long>& p, long long h) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the smallest pages-per-hour speed that copies every stack within h hours.
                static long minSpeed(long[] p, long h) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def min_speed(p: list[int], h: int) -> int:
                    lo, hi = 1, max(p)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        hours = sum((x + mid - 1) // mid for x in p)
                        if hours <= h:
                            hi = mid
                        else:
                            lo = mid + 1
                    return lo
            """,
            "cpp": r"""
                long long minSpeed(const vector<long long>& p, long long h) {
                    long long lo = 1, hi = *max_element(p.begin(), p.end());
                    while (lo < hi) {
                        long long mid = lo + (hi - lo) / 2;
                        long long hours = 0;
                        for (long long x : p) hours += (x + mid - 1) / mid;
                        if (hours <= h) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
            "java": r"""
                static long minSpeed(long[] p, long h) {
                    long lo = 1, hi = 0;
                    for (long x : p) hi = Math.max(hi, x);
                    while (lo < hi) {
                        long mid = lo + (hi - lo) / 2;
                        long hours = 0;
                        for (long x : p) hours += (x + mid - 1) / mid;
                        if (hours <= h) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
        },
        tests=[
            "4 9\n12 5 20 7",
            "3 3\n10 40 25",
            "1 1\n1",
            "1 1000000000\n1000000000",
            "1 7\n50",
            "5 5\n1 1 1 1 1",
            "5 100\n1 1 1 1 1",
            "3 4\n1000000000 1000000000 1000000000",
            "6 10\n9 9 9 9 9 9",
        ],
        big=_copier_big,
    ),
    # ------------------------------------------------------------------ 6
    P(
        id="smallest-truck-for-deadline",
        title="Smallest truck that delivers on time",
        difficulty="medium",
        patterns=["binary-search", "greedy"],
        related=["algo-bs-answer"],
        statement="""
            A courier hub must move `n` parcels to another city, **in the given order**, within `d` days. Each day one
            truck makes one trip carrying the next few parcels in line, as long as their total weight is at most the
            truck's capacity. Parcels can't be split or reordered.

            Print the **smallest capacity** (a whole number of kilograms) that gets every parcel across in at most
            `d` days.
        """,
        input_format="The first line has `n` and `d`. The second line has the `n` parcel weights in order.",
        output_format="Print the smallest capacity.",
        constraints=["1 ≤ d ≤ n ≤ 4·10^4", "1 ≤ weight ≤ 10^5"],
        hints=[
            "For a fixed capacity, filling each day greedily (take parcels until the next won't fit) uses the fewest days.",
            "A bigger truck never needs more days. What are the smallest and largest capacities worth trying?",
            "Binary search the capacity in `[max weight, total weight]`, counting days greedily for each guess.",
        ],
        approach="""
            Fix a capacity `C`. The best plan is **greedy**: keep loading parcels into today's trip until the next
            one would overflow, then start a new day. Loading as much as possible early never hurts, so this gives
            the fewest days `D(C)`.

            `D(C)` never increases as `C` grows, so "`D(C) ≤ d`" switches from false to true exactly once: **binary
            search on the answer**. The smallest useful capacity is the heaviest parcel (or it can never be moved)
            and the largest needed is the total weight (one day). For each `mid`, if `D(mid) ≤ d` set `hi = mid`,
            else `lo = mid + 1`.

            **O(n log(sum))** time, O(1) extra space. Traps: starting the search at 1 (a parcel heavier than `C` makes
            the greedy count wrong or loop forever), and comparing with `<` instead of `≤` when deciding whether a
            parcel fits.
        """,
        complexity="O(n log(sum of weights)) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, d = int(data[0]), int(data[1])
                    print(min_capacity([int(x) for x in data[2 : 2 + n]], d))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, d;
                    cin >> n >> d;
                    vector<long long> w(n);
                    for (auto& x : w) cin >> x;
                    cout << minCapacity(w, d) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        int d = nextInt();
                        long[] w = new long[n];
                        for (int i = 0; i < n; i++) w[i] = nextLong();
                        System.out.println(minCapacity(w, d));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def min_capacity(w: list[int], d: int) -> int:
                    # Return the smallest truck capacity that moves all parcels, in order, within d days.
                    return 0
            """,
            "cpp": r"""
                // Return the smallest truck capacity that moves all parcels, in order, within d days.
                long long minCapacity(const vector<long long>& w, int d) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the smallest truck capacity that moves all parcels, in order, within d days.
                static long minCapacity(long[] w, int d) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def min_capacity(w: list[int], d: int) -> int:
                    def days_needed(cap: int) -> int:
                        days, load = 1, 0
                        for x in w:
                            if load + x > cap:
                                days += 1
                                load = 0
                            load += x
                        return days

                    lo, hi = max(w), sum(w)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if days_needed(mid) <= d:
                            hi = mid
                        else:
                            lo = mid + 1
                    return lo
            """,
            "cpp": r"""
                long long minCapacity(const vector<long long>& w, int d) {
                    auto daysNeeded = [&](long long cap) {
                        int days = 1;
                        long long load = 0;
                        for (long long x : w) {
                            if (load + x > cap) {
                                days++;
                                load = 0;
                            }
                            load += x;
                        }
                        return days;
                    };
                    long long lo = *max_element(w.begin(), w.end());
                    long long hi = accumulate(w.begin(), w.end(), 0LL);
                    while (lo < hi) {
                        long long mid = lo + (hi - lo) / 2;
                        if (daysNeeded(mid) <= d) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
            "java": r"""
                static int daysNeeded(long[] w, long cap) {
                    int days = 1;
                    long load = 0;
                    for (long x : w) {
                        if (load + x > cap) {
                            days++;
                            load = 0;
                        }
                        load += x;
                    }
                    return days;
                }

                static long minCapacity(long[] w, int d) {
                    long lo = 0, hi = 0;
                    for (long x : w) {
                        lo = Math.max(lo, x);
                        hi += x;
                    }
                    while (lo < hi) {
                        long mid = lo + (hi - lo) / 2;
                        if (daysNeeded(w, mid) <= d) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
        },
        tests=[
            "6 3\n4 8 2 6 5 3",
            "4 4\n9 1 1 9",
            "1 1\n42",
            "5 1\n3 3 3 3 3",
            "5 5\n3 3 3 3 3",
            "7 2\n1 2 3 4 5 6 7",
            "4 2\n100000 100000 100000 100000",
            "8 3\n10 1 1 1 1 1 1 10",
            "6 4\n7 2 5 10 8 1",
        ],
        big=_truck_big,
    ),
    # ------------------------------------------------------------------ 7
    P(
        id="summit-of-mountain-trail",
        title="Find the summit of a mountain trail",
        difficulty="easy",
        patterns=["binary-search"],
        related=["algo-bs-variants"],
        statement="""
            A trekking app records the altitude at `n` checkpoints of a trail. The trail climbs **strictly** up to a
            single summit and then goes **strictly** down (one of the two parts may be empty, so the summit can be
            the first or the last checkpoint).

            Print the 0-based index of the summit. Try to use only O(log n) altitude look-ups.
        """,
        input_format="The first line has `n`. The second line has the `n` altitudes.",
        output_format="Print the index of the highest checkpoint.",
        constraints=["1 ≤ n ≤ 4·10^4", "-10^9 ≤ altitude ≤ 10^9", "strictly increasing, then strictly decreasing"],
        hints=[
            "Look at two neighbours `a[mid]` and `a[mid+1]`. What does it tell you if the trail is still going up?",
            "If `a[mid] < a[mid+1]`, you're on the climb, so the summit is to the right of `mid`.",
            "Otherwise the summit is at `mid` or to its left. Shrink `[lo, hi]` until it is a single index.",
        ],
        approach="""
            Compare each middle checkpoint with the one right after it:

            - `a[mid] < a[mid+1]`: we're on the climbing part, so the summit is strictly to the right: `lo = mid + 1`.
            - `a[mid] > a[mid+1]`: we're at the summit or on the way down, so the summit is at `mid` or to the left:
              `hi = mid`.

            Loop while `lo < hi`; then `lo` is the summit. `mid + 1` always exists because `mid < hi`. The invariant
            "the summit is in `lo..hi`" is kept by both moves, and the range shrinks every step.

            **O(log n) time, O(1) space**, compared with O(n) for a scan. The same neighbour comparison also finds *a*
            local peak in any array whose neighbours differ, which is why this trick shows up so often. Trap: writing
            `hi = mid - 1` in the second case and jumping past the summit.
        """,
        complexity="O(log n) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(summit_index([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    cout << summitIndex(a) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = nextLong();
                        System.out.println(summitIndex(a));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def summit_index(a: list[int]) -> int:
                    # Return the index of the highest point of the mountain-shaped list.
                    return 0
            """,
            "cpp": r"""
                // Return the index of the highest point of the mountain-shaped list.
                int summitIndex(const vector<long long>& a) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the index of the highest point of the mountain-shaped list.
                static int summitIndex(long[] a) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def summit_index(a: list[int]) -> int:
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] < a[mid + 1]:
                            lo = mid + 1
                        else:
                            hi = mid
                    return lo
            """,
            "cpp": r"""
                int summitIndex(const vector<long long>& a) {
                    int lo = 0, hi = (int)a.size() - 1;
                    while (lo < hi) {
                        int mid = lo + (hi - lo) / 2;
                        if (a[mid] < a[mid + 1]) lo = mid + 1;
                        else hi = mid;
                    }
                    return lo;
                }
            """,
            "java": r"""
                static int summitIndex(long[] a) {
                    int lo = 0, hi = a.length - 1;
                    while (lo < hi) {
                        int mid = (lo + hi) >>> 1;
                        if (a[mid] < a[mid + 1]) lo = mid + 1;
                        else hi = mid;
                    }
                    return lo;
                }
            """,
        },
        tests=[
            "7\n1200 1450 1900 2350 2100 1800 900",
            "4\n300 200 100 50",
            "1\n5",
            "2\n1 2",
            "2\n2 1",
            "5\n-9 -5 -2 0 3",
            "6\n-1000000000 0 1000000000 999999999 5 -1000000000",
            "8\n1 3 5 7 9 11 13 12",
        ],
        big=_peak_big,
    ),
    # ------------------------------------------------------------------ 8
    P(
        id="lookup-in-sorted-grid",
        title="Look up a number in a sorted grid",
        difficulty="medium",
        patterns=["binary-search", "matrix"],
        related=["algo-bs-variants", "algo-arr-matrix"],
        statement="""
            A stadium prints its ticket numbers on a seating chart of `r` rows and `c` columns. The numbers increase
            from left to right along each row, and the first number of each row is larger than the last number of
            the row above it.

            Answer `q` queries: for each ticket number `x`, print `YES` if it appears on the chart and `NO` otherwise.
        """,
        input_format="""
            The first line has `r`, `c` and `q`. The next `r` lines each have `c` integers: the chart. The last line
            has the `q` query values.
        """,
        output_format="For each query print `YES` or `NO` on its own line.",
        constraints=["1 ≤ r·c ≤ 2·10^4", "1 ≤ q ≤ 2·10^4", "-10^9 ≤ value, x ≤ 10^9", "all chart values are distinct"],
        hints=[
            "Read the chart row by row, left to right. What do you get?",
            "The whole chart is one sorted list of length `r·c` that has been folded into rows.",
            "Binary search on positions `0 .. r·c - 1`; position `p` lives at row `p / c`, column `p % c`.",
        ],
        approach="""
            Reading the chart row after row gives one **sorted list of `r·c` numbers**, because every row is sorted
            and each row starts above where the previous one ended. So binary search positions `0 .. r·c - 1`
            directly, without copying anything: position `p` is the cell `(p / c, p % c)`.

            For each query, run the usual search: compare the cell at `mid` with `x` and keep the half that can still
            contain it. **O(log(r·c)) per query**, O(1) extra space.

            An alternative that works even when rows only overlap (rows and columns sorted separately) is the
            staircase walk from the top-right corner, but it costs O(r + c) per query, which is slower here. Traps:
            mixing up `r` and `c` when converting a position to a cell (divide by the number of **columns**), and
            overflowing `r·c` (not an issue at these sizes, but worth checking).
        """,
        complexity="O(log(r·c)) per query",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    r, c, q = int(data[0]), int(data[1]), int(data[2])
                    vals = [int(x) for x in data[3 : 3 + r * c]]
                    grid = [vals[i * c : (i + 1) * c] for i in range(r)]
                    qs = data[3 + r * c : 3 + r * c + q]
                    print("\n".join("YES" if contains(grid, int(x)) else "NO" for x in qs))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int r, c, q;
                    cin >> r >> c >> q;
                    vector<vector<long long>> grid(r, vector<long long>(c));
                    for (auto& row : grid)
                        for (auto& x : row) cin >> x;
                    string out;
                    while (q--) {
                        long long x;
                        cin >> x;
                        out += contains(grid, x) ? "YES\n" : "NO\n";
                    }
                    cout << out;
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int r = nextInt();
                        int c = nextInt();
                        int q = nextInt();
                        long[][] grid = new long[r][c];
                        for (int i = 0; i < r; i++)
                            for (int j = 0; j < c; j++) grid[i][j] = nextLong();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(contains(grid, nextLong()) ? "YES\n" : "NO\n");
                        System.out.print(sb);
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def contains(grid: list[list[int]], x: int) -> bool:
                    # Return True if x appears in the sorted grid.
                    return False
            """,
            "cpp": r"""
                // Return true if x appears in the sorted grid.
                bool contains(const vector<vector<long long>>& grid, long long x) {
                    return false;
                }
            """,
            "java": r"""
                // Return true if x appears in the sorted grid.
                static boolean contains(long[][] grid, long x) {
                    return false;
                }
            """,
        },
        sol={
            "python": r"""
                def contains(grid: list[list[int]], x: int) -> bool:
                    r, c = len(grid), len(grid[0])
                    lo, hi = 0, r * c - 1
                    while lo <= hi:
                        mid = (lo + hi) // 2
                        v = grid[mid // c][mid % c]
                        if v == x:
                            return True
                        if v < x:
                            lo = mid + 1
                        else:
                            hi = mid - 1
                    return False
            """,
            "cpp": r"""
                bool contains(const vector<vector<long long>>& grid, long long x) {
                    int r = grid.size(), c = grid[0].size();
                    int lo = 0, hi = r * c - 1;
                    while (lo <= hi) {
                        int mid = lo + (hi - lo) / 2;
                        long long v = grid[mid / c][mid % c];
                        if (v == x) return true;
                        if (v < x) lo = mid + 1;
                        else hi = mid - 1;
                    }
                    return false;
                }
            """,
            "java": r"""
                static boolean contains(long[][] grid, long x) {
                    int r = grid.length, c = grid[0].length;
                    int lo = 0, hi = r * c - 1;
                    while (lo <= hi) {
                        int mid = (lo + hi) >>> 1;
                        long v = grid[mid / c][mid % c];
                        if (v == x) return true;
                        if (v < x) lo = mid + 1;
                        else hi = mid - 1;
                    }
                    return false;
                }
            """,
        },
        tests=[
            "3 4 4\n2 5 9 11\n14 18 20 27\n31 33 40 48\n20 21 2 48",
            "1 1 2\n7\n7 8",
            "4 1 3\n-5\n0\n5\n10\n5 -5 6",
            "1 5 3\n1 3 5 7 9\n0 10 4",
            "2 3 4\n-1000000000 -7 0\n1 8 1000000000\n1000000000 -1000000000 2 -8",
            "3 3 3\n10 20 30\n40 50 60\n70 80 90\n35 65 90",
            "2 2 4\n1 2\n3 4\n0 1 4 5",
            "1 4 4\n-6 -4 -2 0\n-5 -6 0 -3",
        ],
        big=_grid_big,
    ),
    # ------------------------------------------------------------------ 9
    P(
        id="middle-value-of-two-sorted-lists",
        title="Middle value of two sorted lists",
        difficulty="hard",
        patterns=["binary-search", "divide-and-conquer"],
        related=["algo-bs-variants"],
        statement="""
            Two exam centres each send their scores already sorted from low to high. The board wants the **median**
            of all scores together, without merging the two lists: aim for O(log(min(m, n))) time.

            The median of `t` values in sorted order is the middle value when `t` is odd, and the average of the two
            middle values when `t` is even. One of the lists may be empty.
        """,
        input_format="""
            The first line has `m`, the second line the `m` scores of the first list (empty if `m = 0`). The third
            line has `n`, the fourth line the `n` scores of the second list (empty if `n = 0`).
        """,
        output_format="Print the median with exactly one digit after the decimal point (for example `7.0` or `-2.5`).",
        constraints=["0 ≤ m, n ≤ 3·10^4", "1 ≤ m + n", "-10^9 ≤ score ≤ 10^9", "each list is in non-decreasing order"],
        hints=[
            "The median splits all values into a left half and a right half. Suppose you take `i` values from the first list for the left half: how many from the second?",
            "A split is right when the biggest value on the left is at most the smallest value on the right, in both directions across the lists.",
            "Binary search `i` over the shorter list. If `A[i-1] > B[j]`, take fewer from A; if `B[j-1] > A[i]`, take more.",
        ],
        approach="""
            Let `t = m + n` and `half = (t + 1) / 2`. Picture cutting list `A` after `i` elements and list `B` after
            `j = half - i` elements. The left side then holds exactly `half` values. The cut is **correct** when
            `A[i-1] ≤ B[j]` and `B[j-1] ≤ A[i]` (treat a missing element as -∞ on the left and +∞ on the right):
            then every left value is ≤ every right value.

            If `A[i-1] > B[j]`, we took too many from `A`, so move `i` left; if `B[j-1] > A[i]`, move `i` right. That
            makes `i` **binary-searchable** over `[0, m]`. Run it on the **shorter** list so that `j` stays in range.

            At the correct cut, the median is `max(left side)` when `t` is odd, or the average of `max(left)` and
            `min(right)` when `t` is even. **O(log min(m, n))** time, O(1) space. Traps: searching the longer list
            (`j` goes negative), forgetting the ±∞ sentinels at the ends, and integer division when averaging.
        """,
        complexity="O(log min(m, n)) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    m = int(data[0])
                    a = [int(x) for x in data[1 : 1 + m]]
                    n = int(data[1 + m])
                    b = [int(x) for x in data[2 + m : 2 + m + n]]
                    print(f"{median_of_two(a, b):.1f}")


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int m, n;
                    cin >> m;
                    vector<long long> a(m);
                    for (auto& x : a) cin >> x;
                    cin >> n;
                    vector<long long> b(n);
                    for (auto& x : b) cin >> x;
                    printf("%.1f\n", medianOfTwo(a, b));
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int m = nextInt();
                        long[] a = new long[m];
                        for (int i = 0; i < m; i++) a[i] = nextLong();
                        int n = nextInt();
                        long[] b = new long[n];
                        for (int i = 0; i < n; i++) b[i] = nextLong();
                        System.out.println(String.format(Locale.ROOT, "%.1f", medianOfTwo(a, b)));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def median_of_two(a: list[int], b: list[int]) -> float:
                    # Return the median of all values in the two sorted lists.
                    return 0.0
            """,
            "cpp": r"""
                // Return the median of all values in the two sorted lists.
                double medianOfTwo(const vector<long long>& a, const vector<long long>& b) {
                    return 0.0;
                }
            """,
            "java": r"""
                // Return the median of all values in the two sorted lists.
                static double medianOfTwo(long[] a, long[] b) {
                    return 0.0;
                }
            """,
        },
        sol={
            "python": r"""
                def median_of_two(a: list[int], b: list[int]) -> float:
                    if len(a) > len(b):
                        a, b = b, a
                    m, n = len(a), len(b)
                    half = (m + n + 1) // 2
                    lo, hi = 0, m
                    neg, pos = float("-inf"), float("inf")
                    while True:
                        i = (lo + hi) // 2
                        j = half - i
                        a_left = a[i - 1] if i > 0 else neg
                        a_right = a[i] if i < m else pos
                        b_left = b[j - 1] if j > 0 else neg
                        b_right = b[j] if j < n else pos
                        if a_left > b_right:
                            hi = i - 1
                        elif b_left > a_right:
                            lo = i + 1
                        else:
                            left = max(a_left, b_left)
                            if (m + n) % 2 == 1:
                                return float(left)
                            return (left + min(a_right, b_right)) / 2
            """,
            "cpp": r"""
                double medianOfTwo(const vector<long long>& a0, const vector<long long>& b0) {
                    const vector<long long>& a = a0.size() <= b0.size() ? a0 : b0;
                    const vector<long long>& b = a0.size() <= b0.size() ? b0 : a0;
                    int m = a.size(), n = b.size();
                    int half = (m + n + 1) / 2;
                    int lo = 0, hi = m;
                    const long long NEG = LLONG_MIN, POS = LLONG_MAX;
                    while (true) {
                        int i = (lo + hi) / 2, j = half - i;
                        long long aL = i > 0 ? a[i - 1] : NEG, aR = i < m ? a[i] : POS;
                        long long bL = j > 0 ? b[j - 1] : NEG, bR = j < n ? b[j] : POS;
                        if (aL > bR) {
                            hi = i - 1;
                        } else if (bL > aR) {
                            lo = i + 1;
                        } else {
                            long long left = max(aL, bL);
                            if ((m + n) % 2 == 1) return (double)left;
                            return (left + min(aR, bR)) / 2.0;
                        }
                    }
                }
            """,
            "java": r"""
                static double medianOfTwo(long[] a, long[] b) {
                    if (a.length > b.length) {
                        long[] t = a;
                        a = b;
                        b = t;
                    }
                    int m = a.length, n = b.length;
                    int half = (m + n + 1) / 2;
                    int lo = 0, hi = m;
                    while (true) {
                        int i = (lo + hi) / 2, j = half - i;
                        long aL = i > 0 ? a[i - 1] : Long.MIN_VALUE, aR = i < m ? a[i] : Long.MAX_VALUE;
                        long bL = j > 0 ? b[j - 1] : Long.MIN_VALUE, bR = j < n ? b[j] : Long.MAX_VALUE;
                        if (aL > bR) {
                            hi = i - 1;
                        } else if (bL > aR) {
                            lo = i + 1;
                        } else {
                            long left = Math.max(aL, bL);
                            if ((m + n) % 2 == 1) return (double) left;
                            return (left + Math.min(aR, bR)) / 2.0;
                        }
                    }
                }
            """,
        },
        tests=[
            "3\n12 30 45\n2\n18 40",
            "2\n5 9\n2\n6 20",
            "0\n\n1\n-4",
            "1\n7\n0\n",
            "0\n\n2\n3 4",
            "4\n1 1 1 1\n4\n1 1 1 1",
            "3\n-10 -3 -2\n2\n-1 0",
            "1\n1000000000\n1\n999999999",
            "1\n-1000000000\n1\n-999999999",
            "5\n1 2 3 4 5\n3\n100 200 300",
            "2\n50 60\n6\n1 2 3 4 5 6",
            "1\n-1\n1\n0",
        ],
        big=_median_big,
    ),
    # ------------------------------------------------------------------ 10
    P(
        id="kth-smallest-in-sorted-grid",
        title="k-th smallest number in a sorted grid",
        difficulty="hard",
        patterns=["binary-search", "matrix"],
        related=["algo-bs-answer", "algo-arr-matrix"],
        statement="""
            A city's pollution map is an `n × n` grid of readings where **every row and every column is sorted** from
            small to large (readings can repeat). The analyst needs the `k`-th smallest reading in the whole grid,
            counting repeats (so in `1 1 2` the 2nd smallest is `1`).

            Find it without sorting all `n²` readings.
        """,
        input_format="The first line has `n` and `k`. The next `n` lines each have `n` integers: the grid.",
        output_format="Print the `k`-th smallest reading.",
        constraints=["1 ≤ n ≤ 200", "1 ≤ k ≤ n²", "-10^9 ≤ reading ≤ 10^9", "each row and each column is non-decreasing"],
        hints=[
            "Instead of searching for a position, search for the **value**. For a guess `v`, how many readings are `≤ v`?",
            "Counting readings `≤ v` takes O(n): start at the bottom-left corner and walk up or right like a staircase.",
            "Binary search `v` between the smallest and largest reading; the answer is the smallest `v` whose count is `≥ k`.",
        ],
        approach="""
            Binary search on the **answer value**, not on positions. Let `count(v)` be the number of readings `≤ v`.
            It never decreases as `v` grows, and the answer is the **smallest `v` with `count(v) ≥ k`**. That value
            always exists in the grid: if `v` were not a reading, `v - 1` would have the same count.

            `count(v)` takes O(n) with a **staircase walk**: start at the bottom-left cell. If it is `≤ v`, the whole
            column above it is too, so add `row + 1` and step right; otherwise step up. Each step leaves a row or a
            column, so at most `2n` steps.

            Search `v` in `[grid[0][0], grid[n-1][n-1]]`, about 32 rounds: **O(n log R)** where `R` is the value range,
            O(1) extra space. Sorting all readings costs O(n² log n). Traps: taking the midpoint with `(lo + hi) / 2`
            on negatives in C++/Java (it rounds toward zero; use `lo + (hi - lo) / 2`), and stopping at a `v` whose
            count equals `k` but which is not itself in the grid.
        """,
        complexity="O(n log R) time, O(1) space",
        tpl={
            "python": r"""
                import sys


                @@FUNC@@


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    vals = [int(x) for x in data[2 : 2 + n * n]]
                    grid = [vals[i * n : (i + 1) * n] for i in range(n)]
                    print(kth_smallest(grid, k))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                @@FUNC@@

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long k;
                    cin >> n >> k;
                    vector<vector<long long>> grid(n, vector<long long>(n));
                    for (auto& row : grid)
                        for (auto& x : row) cin >> x;
                    cout << kthSmallest(grid, k) << '\n';
                }
            """,
            "java": r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    @@FUNC@@

                    @@READER@@

                    public static void main(String[] args) throws IOException {
                        readAll();
                        int n = nextInt();
                        long k = nextLong();
                        long[][] grid = new long[n][n];
                        for (int i = 0; i < n; i++)
                            for (int j = 0; j < n; j++) grid[i][j] = nextLong();
                        System.out.println(kthSmallest(grid, k));
                    }
                }
            """,
        },
        stub={
            "python": r"""
                def kth_smallest(grid: list[list[int]], k: int) -> int:
                    # Return the k-th smallest reading (1-based, counting repeats).
                    return 0
            """,
            "cpp": r"""
                // Return the k-th smallest reading (1-based, counting repeats).
                long long kthSmallest(const vector<vector<long long>>& grid, long long k) {
                    return 0;
                }
            """,
            "java": r"""
                // Return the k-th smallest reading (1-based, counting repeats).
                static long kthSmallest(long[][] grid, long k) {
                    return 0;
                }
            """,
        },
        sol={
            "python": r"""
                def kth_smallest(grid: list[list[int]], k: int) -> int:
                    n = len(grid)

                    def count_at_most(v: int) -> int:
                        row, col, cnt = n - 1, 0, 0
                        while row >= 0 and col < n:
                            if grid[row][col] <= v:
                                cnt += row + 1
                                col += 1
                            else:
                                row -= 1
                        return cnt

                    lo, hi = grid[0][0], grid[n - 1][n - 1]
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if count_at_most(mid) >= k:
                            hi = mid
                        else:
                            lo = mid + 1
                    return lo
            """,
            "cpp": r"""
                long long kthSmallest(const vector<vector<long long>>& grid, long long k) {
                    int n = grid.size();
                    auto countAtMost = [&](long long v) {
                        long long cnt = 0;
                        int row = n - 1, col = 0;
                        while (row >= 0 && col < n) {
                            if (grid[row][col] <= v) {
                                cnt += row + 1;
                                col++;
                            } else {
                                row--;
                            }
                        }
                        return cnt;
                    };
                    long long lo = grid[0][0], hi = grid[n - 1][n - 1];
                    while (lo < hi) {
                        long long mid = lo + (hi - lo) / 2;
                        if (countAtMost(mid) >= k) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
            "java": r"""
                static long countAtMost(long[][] grid, long v) {
                    int n = grid.length;
                    long cnt = 0;
                    int row = n - 1, col = 0;
                    while (row >= 0 && col < n) {
                        if (grid[row][col] <= v) {
                            cnt += row + 1;
                            col++;
                        } else {
                            row--;
                        }
                    }
                    return cnt;
                }

                static long kthSmallest(long[][] grid, long k) {
                    int n = grid.length;
                    long lo = grid[0][0], hi = grid[n - 1][n - 1];
                    while (lo < hi) {
                        long mid = lo + (hi - lo) / 2;
                        if (countAtMost(grid, mid) >= k) hi = mid;
                        else lo = mid + 1;
                    }
                    return lo;
                }
            """,
        },
        tests=[
            "3 5\n2 6 9\n4 7 12\n8 10 15",
            "2 2\n1 1\n1 2",
            "1 1\n-42",
            "2 4\n1 3\n2 4",
            "3 1\n-9 -5 0\n-8 -4 1\n-7 -3 2",
            "3 9\n-9 -5 0\n-8 -4 1\n-7 -3 2",
            "3 4\n5 5 5\n5 5 5\n5 5 5",
            "2 3\n-1000000000 0\n0 1000000000",
            "4 7\n1 2 3 4\n2 3 4 5\n3 4 5 6\n4 5 6 7",
        ],
        big=_kth_big,
    ),
]

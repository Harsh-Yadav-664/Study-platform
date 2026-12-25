"""Contest data structures: Fenwick trees, segment trees, sparse tables, DSU and offline tricks."""
from __future__ import annotations

import random
import textwrap

from plib import code, md, problem


def _ops_big_fenwick():
    rnd = random.Random(1801)
    n, q = 20_000, 15_000
    a = [rnd.randint(-999, 999) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, a))]
    for i in range(q):
        if i % 2 == 0:
            lines.append(f"1 {rnd.randint(1, n)} {rnd.randint(-999, 999)}")
        else:
            l = rnd.randint(1, n // 4)
            lines.append(f"2 {l} {rnd.randint(n - n // 4, n)}")
    return ["\n".join(lines)]


def _ops_big_segmin():
    rnd = random.Random(1802)
    n, q = 20_000, 14_000
    a = [rnd.randint(-9999, 9999) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, a))]
    for i in range(q):
        if i % 3 == 0:
            lines.append(f"1 {rnd.randint(1, n)} {rnd.randint(-9999, 9999)}")
        else:
            l = rnd.randint(1, n // 4)
            lines.append(f"2 {l} {rnd.randint(n - n // 4, n)}")
    return ["\n".join(lines)]


def _ops_big_lazy():
    rnd = random.Random(1803)
    n, q = 20_000, 14_000
    a = [rnd.randint(0, 999) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, a))]
    for i in range(q):
        l = rnd.randint(1, n // 4)
        r = rnd.randint(n - n // 4, n)
        if i % 2 == 0:
            lines.append(f"1 {l} {r} {rnd.randint(-999, 999)}")
        else:
            lines.append(f"2 {l} {r}")
    return ["\n".join(lines)]


def _sparse_big():
    rnd = random.Random(1804)
    n, q = 20_000, 15_000
    a = [rnd.randint(0, 9999) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, a))]
    for _ in range(q):
        l = rnd.randint(1, n // 3)
        lines.append(f"{l} {rnd.randint(n - n // 3, n)}")
    return ["\n".join(lines)]


def _inv_big():
    rnd = random.Random(1805)
    n = 100_000
    a = [rnd.randint(0, 9) for _ in range(n)]
    b = sorted((rnd.randint(1, 10**5) for _ in range(40_000)), reverse=True)
    return [f"{n}\n{' '.join(map(str, a))}", f"{len(b)}\n{' '.join(map(str, b))}"]


def _dsu_big():
    rnd = random.Random(1806)
    n, q = 100_000, 20_000
    lines = [f"{n} {q}"]
    for i in range(q):
        t = 1 if i % 2 == 0 else rnd.choice((2, 3))
        if t == 1:
            # chain-like joins so a naive "relabel everything" approach gets slow
            a = rnd.randint(1, 2000)
            lines.append(f"1 {a} {rnd.randint(1, n)}")
        elif t == 2:
            lines.append(f"2 {rnd.randint(1, n)}")
        else:
            lines.append(f"3 {rnd.randint(1, 2000)} {rnd.randint(1, n)}")
    return ["\n".join(lines)]


def _kth_big():
    rnd = random.Random(1807)
    q = 30_000
    lines = [str(q)]
    live = []
    for i in range(q):
        r = rnd.random()
        if r < 0.55 or not live:
            x = rnd.randint(1, 10**6)
            live.append(x)
            lines.append(f"1 {x}")
        elif r < 0.7:
            j = rnd.randrange(len(live))
            live[j], live[-1] = live[-1], live[j]
            lines.append(f"2 {live.pop()}")
        else:
            lines.append(f"3 {rnd.randint(1, len(live) + 2)}")
    return ["\n".join(lines)]


def _distinct_big():
    rnd = random.Random(1808)
    n, q = 15_000, 15_000
    a = [rnd.randint(1, 3000) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, a))]
    for _ in range(q):
        l = rnd.randint(1, n // 3)
        lines.append(f"{l} {rnd.randint(n - n // 3, n)}")
    return ["\n".join(lines)]


def _grid_big():
    rnd = random.Random(1809)
    n, m, q = 300, 300, 10_000
    rows = ["".join(rnd.choice("0123456789") for _ in range(m)) for _ in range(n)]
    lines = [f"{n} {m}", *rows, str(q)]
    for _ in range(q):
        r1, r2 = rnd.randint(1, 60), rnd.randint(240, n)
        c1, c2 = rnd.randint(1, 60), rnd.randint(240, m)
        lines.append(f"{r1} {c1} {r2} {c2}")
    return ["\n".join(lines)]


def _median_big():
    rnd = random.Random(1810)
    n, k = 40_000, 20_000
    a = [rnd.randint(-99999, 99999) for _ in range(n)]
    return [f"{n} {k}\n{' '.join(map(str, a))}"]


JAVA_IO = """
    static StreamTokenizer in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in)));

    static int ni() throws IOException {
        in.nextToken();
        return (int) in.nval;
    }
"""
JAVA_IO = textwrap.indent(JAVA_IO, " " * 16)  # line up with the class body inside the code blocks below

PROBLEMS = [
    # ------------------------------------------------------------------ Fenwick
    problem(
        id="cp-fenwick-savings-jars",
        title="Savings jars with deposits and range totals",
        difficulty="easy",
        track="cp",
        patterns=["fenwick-tree", "prefix-sums"],
        related=["cp-ds-fenwick"],
        statement="""
            A school runs a savings drive. There are `n` jars in a row on a shelf, numbered 1 to `n`, and jar `i`
            starts with `a_i` rupees. Then `q` events happen, one after another:

            - `1 i x`: `x` rupees are put into jar `i` (a negative `x` means money was taken out).
            - `2 l r`: the class teacher asks how much money jars `l` to `r` hold **together** right now.

            Answer every question of type 2, in order.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `n` integers `a_1 … a_n`.
            Each of the next `q` lines is one event, in one of the two forms above.
        """,
        output_format="For every event of type 2, print the total on its own line.",
        constraints=[
            "1 ≤ n, q ≤ 2·10^4",
            "-10^9 ≤ a_i, x ≤ 10^9",
            "1 ≤ i ≤ n, 1 ≤ l ≤ r ≤ n",
            "there is at least one event of type 2",
        ],
        hints=[
            "Adding up `l..r` again for every question costs O(n) each time. A plain prefix-sum array answers fast but breaks on every deposit.",
            "You want a structure where both \"add to one position\" and \"sum of a prefix\" take O(log n).",
            "A Fenwick tree (binary indexed tree) does exactly that; a range total is `prefix(r) - prefix(l - 1)`.",
        ],
        approach="""
            A **Fenwick tree** stores, at index `i`, the sum of a block of the array that ends at `i` and has length
            `i & -i` (the lowest set bit of `i`). With that layout:

            - **add(i, x)**: walk `i += i & -i` and add `x` to each cell you visit: those are exactly the blocks
              that contain position `i`.
            - **prefix(i)**: walk `i -= i & -i` and add up the cells: the blocks tile `1..i` with no overlap.

            Each walk visits at most `log2(n) + 1` cells, so both operations are **O(log n)**. A range total is
            `prefix(r) - prefix(l - 1)`.

            You can build the tree in O(n) by pushing each cell's value into its parent `i + (i & -i)` once, or
            simply call `add` for every starting value in O(n log n).

            Common traps: Fenwick trees are **1-based** (index 0 would loop forever because `0 & -0 = 0`), and the
            totals can reach about 2·10^13, so use 64-bit integers in C++ and Java.
        """,
        complexity="O((n + q) log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int], events: list[tuple[int, int, int]]) -> list[int]:
                    # Return the answers to the type-2 events, in order.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        events.append((int(data[pos]), int(data[pos + 1]), int(data[pos + 2])))
                        pos += 3
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the answers to the type-2 events, in order.
                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 3>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) cin >> e[0] >> e[1] >> e[2];
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the answers to the type-2 events, in order.
                    static List<Long> solve(long[] a, int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) for (int j = 0; j < 3; j++) events[i][j] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int], events: list[tuple[int, int, int]]) -> list[int]:
                    n = len(a)
                    tree = [0] * (n + 1)
                    for i, v in enumerate(a, 1):  # O(n) build
                        tree[i] += v
                        parent = i + (i & -i)
                        if parent <= n:
                            tree[parent] += tree[i]

                    def prefix(i: int) -> int:
                        s = 0
                        while i > 0:
                            s += tree[i]
                            i -= i & -i
                        return s

                    out = []
                    for t, x, y in events:
                        if t == 1:
                            i = x
                            while i <= n:
                                tree[i] += y
                                i += i & -i
                        else:
                            out.append(prefix(y) - prefix(x - 1))
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        events.append((int(data[pos]), int(data[pos + 1]), int(data[pos + 2])))
                        pos += 3
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 3>>& events) {
                    int n = a.size();
                    vector<long long> tree(n + 1, 0);
                    for (int i = 1; i <= n; i++) {
                        tree[i] += a[i - 1];
                        int parent = i + (i & -i);
                        if (parent <= n) tree[parent] += tree[i];
                    }
                    auto prefix = [&](int i) {
                        long long s = 0;
                        for (; i > 0; i -= i & -i) s += tree[i];
                        return s;
                    };
                    vector<long long> out;
                    for (auto& e : events) {
                        if (e[0] == 1) {
                            for (int i = e[1]; i <= n; i += i & -i) tree[i] += e[2];
                        } else {
                            out.push_back(prefix(e[2]) - prefix(e[1] - 1));
                        }
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) cin >> e[0] >> e[1] >> e[2];
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long[] tree;

                    static long prefix(int i) {
                        long s = 0;
                        for (; i > 0; i -= i & -i) s += tree[i];
                        return s;
                    }

                    static List<Long> solve(long[] a, int[][] events) {
                        int n = a.length;
                        tree = new long[n + 1];
                        for (int i = 1; i <= n; i++) {
                            tree[i] += a[i - 1];
                            int parent = i + (i & -i);
                            if (parent <= n) tree[parent] += tree[i];
                        }
                        List<Long> out = new ArrayList<>();
                        for (int[] e : events) {
                            if (e[0] == 1) {
                                for (int i = e[1]; i <= n; i += i & -i) tree[i] += e[2];
                            } else {
                                out.add(prefix(e[2]) - prefix(e[1] - 1));
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) for (int j = 0; j < 3; j++) events[i][j] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "5 4\n3 1 4 1 5\n2 1 5\n1 3 -2\n2 2 4\n2 3 3",
            "3 3\n10 20 30\n2 2 3\n1 1 5\n2 1 1",
            "1 2\n7\n2 1 1\n1 1 -7",
            "1 3\n-1000000000\n1 1 -1000000000\n2 1 1\n2 1 1",
            "6 5\n0 0 0 0 0 0\n1 6 5\n1 1 3\n2 1 6\n2 2 5\n2 6 6",
            "4 6\n1000000000 1000000000 1000000000 1000000000\n2 1 4\n1 2 1000000000\n2 1 4\n2 2 2\n1 4 -5\n2 3 4",
            "5 5\n-1 -2 -3 -4 -5\n2 1 5\n2 2 2\n1 5 10\n2 4 5\n2 1 3",
            "2 4\n5 5\n2 1 2\n1 1 0\n1 2 -5\n2 1 2",
        ],
        big=_ops_big_fenwick,
    ),
    # ------------------------------------------------------------------ segment tree min
    problem(
        id="cp-segtree-coldest-reading",
        title="Coldest reading with sensor corrections",
        difficulty="medium",
        track="cp",
        patterns=["segment-tree"],
        related=["cp-ds-segment-tree"],
        statement="""
            A hill-station weather log has `n` temperature readings, one per hour, numbered 1 to `n`. Some readings
            were wrong and get corrected later, and meanwhile people ask for the coldest reading in a stretch of
            hours. Process `q` events in order:

            - `1 i v`: reading `i` is corrected to `v` (it **replaces** the old value).
            - `2 l r`: print the smallest reading among hours `l` to `r`.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has the `n` readings.
            Each of the next `q` lines is one event, `1 i v` or `2 l r`.
        """,
        output_format="For every event of type 2, print the minimum on its own line.",
        constraints=[
            "1 ≤ n, q ≤ 2·10^4",
            "-10^9 ≤ reading, v ≤ 10^9",
            "1 ≤ i ≤ n, 1 ≤ l ≤ r ≤ n",
            "there is at least one event of type 2",
        ],
        hints=[
            "Scanning `l..r` each time is O(n) per question. A sparse table answers fast but can't handle corrections.",
            "Picture a binary tree over the hours where every node stores the minimum of its stretch. A correction only changes the nodes above one leaf.",
            "Any range `l..r` splits into O(log n) whole nodes. In an iterative tree of size `2·size`, walk `l` and `r` upward together and take a node whenever it sticks out of the range.",
        ],
        approach="""
            Build a **segment tree**: leaves hold the readings, and every inner node holds the minimum of its two
            children. Store it in one array of length `2·size` (where `size` is the next power of two ≥ n), with
            the children of node `v` at `2v` and `2v + 1` and the leaves at `size … size + n - 1`. Unused leaves hold
            "+infinity" so they never win.

            - **Correction**: overwrite the leaf, then walk up `v //= 2` recomputing `min(children)`: O(log n).
            - **Query `l..r`**: use the half-open range `[l, r + 1)` on leaf indices. While `l < r`: if `l` is a
              right child (`l` odd) it is the edge of the range, so take it and step `l += 1`; if `r` is odd, step
              `r -= 1` and take it; then move both up a level. Each level takes at most two nodes, so O(log n).

            This is correct because the nodes taken cover every hour of `l..r` exactly once, and the minimum is the
            minimum of the pieces.

            Traps: corrections **replace** a value, they don't add to it; and the infinity must be larger than any
            reading (10^9 fits in a 32-bit int, but use something safe like `LLONG_MAX` or `Integer.MAX_VALUE`).
        """,
        complexity="O(n + q log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int], events: list[tuple[int, int, int]]) -> list[int]:
                    # Return the answers to the type-2 events (range minimums), in order.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        events.append((int(data[pos]), int(data[pos + 1]), int(data[pos + 2])))
                        pos += 3
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the answers to the type-2 events (range minimums), in order.
                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 3>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) cin >> e[0] >> e[1] >> e[2];
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the answers to the type-2 events (range minimums), in order.
                    static List<Integer> solve(int[] a, int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) for (int j = 0; j < 3; j++) events[i][j] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int], events: list[tuple[int, int, int]]) -> list[int]:
                    n = len(a)
                    size = 1
                    while size < n:
                        size *= 2
                    INF = float("inf")
                    t = [INF] * (2 * size)
                    t[size : size + n] = a
                    for v in range(size - 1, 0, -1):
                        t[v] = min(t[2 * v], t[2 * v + 1])
                    out = []
                    for typ, x, y in events:
                        if typ == 1:
                            v = size + x - 1
                            t[v] = y
                            v //= 2
                            while v:
                                t[v] = min(t[2 * v], t[2 * v + 1])
                                v //= 2
                        else:
                            l, r = x - 1 + size, y + size  # half-open [l, r)
                            best = INF
                            while l < r:
                                if l & 1:
                                    best = min(best, t[l])
                                    l += 1
                                if r & 1:
                                    r -= 1
                                    best = min(best, t[r])
                                l //= 2
                                r //= 2
                            out.append(best)
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        events.append((int(data[pos]), int(data[pos + 1]), int(data[pos + 2])))
                        pos += 3
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 3>>& events) {
                    int n = a.size(), size = 1;
                    while (size < n) size *= 2;
                    const long long INF = LLONG_MAX;
                    vector<long long> t(2 * size, INF);
                    for (int i = 0; i < n; i++) t[size + i] = a[i];
                    for (int v = size - 1; v > 0; v--) t[v] = min(t[2 * v], t[2 * v + 1]);
                    vector<long long> out;
                    for (auto& e : events) {
                        if (e[0] == 1) {
                            int v = size + e[1] - 1;
                            t[v] = e[2];
                            for (v /= 2; v > 0; v /= 2) t[v] = min(t[2 * v], t[2 * v + 1]);
                        } else {
                            long long best = INF;
                            for (int l = e[1] - 1 + size, r = e[2] + size; l < r; l /= 2, r /= 2) {
                                if (l & 1) best = min(best, t[l++]);
                                if (r & 1) best = min(best, t[--r]);
                            }
                            out.push_back(best);
                        }
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) cin >> e[0] >> e[1] >> e[2];
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static List<Integer> solve(int[] a, int[][] events) {
                        int n = a.length, size = 1;
                        while (size < n) size *= 2;
                        int[] t = new int[2 * size];
                        Arrays.fill(t, Integer.MAX_VALUE);
                        System.arraycopy(a, 0, t, size, n);
                        for (int v = size - 1; v > 0; v--) t[v] = Math.min(t[2 * v], t[2 * v + 1]);
                        List<Integer> out = new ArrayList<>();
                        for (int[] e : events) {
                            if (e[0] == 1) {
                                int v = size + e[1] - 1;
                                t[v] = e[2];
                                for (v /= 2; v > 0; v /= 2) t[v] = Math.min(t[2 * v], t[2 * v + 1]);
                            } else {
                                int best = Integer.MAX_VALUE;
                                for (int l = e[1] - 1 + size, r = e[2] + size; l < r; l /= 2, r /= 2) {
                                    if ((l & 1) == 1) best = Math.min(best, t[l++]);
                                    if ((r & 1) == 1) best = Math.min(best, t[--r]);
                                }
                                out.add(best);
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) for (int j = 0; j < 3; j++) events[i][j] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "6 5\n12 7 9 15 4 10\n2 1 3\n2 2 6\n1 5 20\n2 2 6\n2 4 6",
            "3 3\n-5 0 5\n2 1 3\n1 1 8\n2 1 3",
            "1 3\n42\n2 1 1\n1 1 -42\n2 1 1",
            "5 4\n3 3 3 3 3\n2 1 5\n1 3 3\n2 2 4\n2 5 5",
            "4 4\n1000000000 -1000000000 7 7\n2 1 1\n2 1 4\n1 2 1000000000\n2 1 4",
            "7 6\n9 8 7 6 5 4 3\n2 1 7\n1 7 100\n2 1 7\n1 6 100\n2 6 7\n2 1 1",
            "5 5\n2 9 4 7 1\n1 1 10\n1 2 10\n2 1 2\n1 5 0\n2 3 5",
            "2 3\n-1 -2\n2 1 2\n2 2 2\n2 1 1",
        ],
        big=_ops_big_segmin,
    ),
    # ------------------------------------------------------------------ range add, range sum
    problem(
        id="cp-range-bonus-range-total",
        title="Range bonuses and range totals",
        difficulty="hard",
        track="cp",
        patterns=["segment-tree", "fenwick-tree", "lazy-propagation"],
        related=["cp-ds-lazy", "cp-ds-fenwick"],
        statement="""
            A delivery company tracks the earnings of `n` riders standing in a line, numbered 1 to `n`; rider `i`
            starts with `a_i` rupees. During a festival week the manager keeps handing out bonuses to whole groups
            of neighbouring riders and asking for group totals. Process `q` events in order:

            - `1 l r x`: every rider from `l` to `r` gets `x` rupees added (a negative `x` is a fine).
            - `2 l r`: print the total earnings of riders `l` to `r`.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `a_1 … a_n`.
            Each of the next `q` lines is `1 l r x` or `2 l r`.
        """,
        output_format="For every event of type 2, print the total on its own line.",
        constraints=[
            "1 ≤ n, q ≤ 2·10^4",
            "-10^9 ≤ a_i ≤ 10^9, -10^6 ≤ x ≤ 10^6",
            "1 ≤ l ≤ r ≤ n",
            "there is at least one event of type 2",
        ],
        hints=[
            "Updating every rider in `l..r` one by one is O(n) per bonus. You need both updates and sums to touch only O(log n) places.",
            "Lazy idea: a segment tree node can remember \"everyone below me still owes `+x`\" and push it to its children only when someone looks inside.",
            "Fenwick alternative: write the bonus as a difference array `d` (`d[l] += x`, `d[r+1] -= x`). Then `prefix(i) = (i+1)·Σd[j] - Σ j·d[j]` over `j ≤ i`, so two Fenwick trees (one for `d[j]`, one for `j·d[j]`) give prefix sums.",
        ],
        approach="""
            **Lazy segment tree.** Each node stores the sum of its stretch and a pending "add" tag. A bonus on
            `l..r` stops at the O(log n) nodes that lie fully inside the range: it adds `x · length` to their sum
            and `x` to their tag. Before a later operation goes *into* a tagged node, it pushes the tag down to both
            children. A sum query collects the same O(log n) nodes.

            **Two Fenwick trees** (shorter to write). Let `d` be the difference array of the bonuses, so the bonus
            part of rider `i` is `d[1] + … + d[i]`. The total bonus on riders `1..p` is

            `Σ_{i ≤ p} Σ_{j ≤ i} d[j] = Σ_{j ≤ p} d[j] · (p - j + 1) = (p + 1)·Σ d[j] - Σ j·d[j]`.

            Keep one Fenwick tree over `d[j]` and one over `j·d[j]`. A bonus is four point updates; a prefix is two
            Fenwick sums; a range is `prefix(r) - prefix(l - 1)`, plus the original prefix sums of `a`.

            Both are O(log n) per event. Trap: totals reach about 2·10^13 and the `j·d[j]` tree is larger still, so
            use 64-bit integers everywhere.
        """,
        complexity="O((n + q) log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int], events: list[list[int]]) -> list[int]:
                    # events[k] is [1, l, r, x] or [2, l, r]. Return the type-2 totals, in order.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        size = 4 if data[pos] == b"1" else 3
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // events[k] is {1, l, r, x} or {2, l, r, 0}. Return the type-2 totals, in order.
                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 4>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 4>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1] >> e[2];
                        e[3] = 0;
                        if (e[0] == 1) cin >> e[3];
                    }
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // events[k] is {1, l, r, x} or {2, l, r, 0}. Return the type-2 totals, in order.
                    static List<Long> solve(long[] a, int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][4];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            events[i][2] = ni();
                            if (events[i][0] == 1) events[i][3] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int], events: list[list[int]]) -> list[int]:
                    n = len(a)
                    base = [0] * (n + 1)
                    for i, v in enumerate(a, 1):
                        base[i] = base[i - 1] + v
                    t1 = [0] * (n + 2)  # Fenwick over d[j]
                    t2 = [0] * (n + 2)  # Fenwick over j * d[j]

                    def add(j: int, x: int) -> None:
                        wx = j * x
                        while j <= n:
                            t1[j] += x
                            t2[j] += wx
                            j += j & -j

                    def prefix(p: int) -> int:
                        s1 = s2 = 0
                        j = p
                        while j > 0:
                            s1 += t1[j]
                            s2 += t2[j]
                            j -= j & -j
                        return base[p] + (p + 1) * s1 - s2

                    out = []
                    for e in events:
                        if e[0] == 1:
                            _, l, r, x = e
                            add(l, x)
                            add(r + 1, -x)
                        else:
                            out.append(prefix(e[2]) - prefix(e[1] - 1))
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    pos = 2 + n
                    events = []
                    for _ in range(q):
                        size = 4 if data[pos] == b"1" else 3
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(map(str, solve(a, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Lazy segment tree: sum per node plus a pending add for the whole node.
                struct Lazy {
                    int n;
                    vector<long long> sum, tag;
                    Lazy(const vector<long long>& a) : n(a.size()), sum(4 * a.size()), tag(4 * a.size()) { build(1, 0, n - 1, a); }
                    void build(int v, int lo, int hi, const vector<long long>& a) {
                        if (lo == hi) { sum[v] = a[lo]; return; }
                        int mid = (lo + hi) / 2;
                        build(2 * v, lo, mid, a);
                        build(2 * v + 1, mid + 1, hi, a);
                        sum[v] = sum[2 * v] + sum[2 * v + 1];
                    }
                    void apply(int v, int lo, int hi, long long x) {
                        sum[v] += x * (hi - lo + 1);
                        tag[v] += x;
                    }
                    void push(int v, int lo, int hi) {
                        if (tag[v] == 0) return;
                        int mid = (lo + hi) / 2;
                        apply(2 * v, lo, mid, tag[v]);
                        apply(2 * v + 1, mid + 1, hi, tag[v]);
                        tag[v] = 0;
                    }
                    void update(int v, int lo, int hi, int l, int r, long long x) {
                        if (r < lo || hi < l) return;
                        if (l <= lo && hi <= r) { apply(v, lo, hi, x); return; }
                        push(v, lo, hi);
                        int mid = (lo + hi) / 2;
                        update(2 * v, lo, mid, l, r, x);
                        update(2 * v + 1, mid + 1, hi, l, r, x);
                        sum[v] = sum[2 * v] + sum[2 * v + 1];
                    }
                    long long query(int v, int lo, int hi, int l, int r) {
                        if (r < lo || hi < l) return 0;
                        if (l <= lo && hi <= r) return sum[v];
                        push(v, lo, hi);
                        int mid = (lo + hi) / 2;
                        return query(2 * v, lo, mid, l, r) + query(2 * v + 1, mid + 1, hi, l, r);
                    }
                };

                vector<long long> solve(const vector<long long>& a, const vector<array<long long, 4>>& events) {
                    Lazy st(a);
                    int n = a.size();
                    vector<long long> out;
                    for (auto& e : events) {
                        if (e[0] == 1) st.update(1, 0, n - 1, e[1] - 1, e[2] - 1, e[3]);
                        else out.push_back(st.query(1, 0, n - 1, e[1] - 1, e[2] - 1));
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 4>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1] >> e[2];
                        e[3] = 0;
                        if (e[0] == 1) cin >> e[3];
                    }
                    string out;
                    for (long long v : solve(a, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int n;
                    static long[] t1, t2, base;

                    static void add(int j, long x) {
                        long wx = j * x;
                        for (; j <= n; j += j & -j) {
                            t1[j] += x;
                            t2[j] += wx;
                        }
                    }

                    static long prefix(int p) {
                        long s1 = 0, s2 = 0;
                        for (int j = p; j > 0; j -= j & -j) {
                            s1 += t1[j];
                            s2 += t2[j];
                        }
                        return base[p] + (p + 1) * s1 - s2;
                    }

                    static List<Long> solve(long[] a, int[][] events) {
                        n = a.length;
                        base = new long[n + 1];
                        for (int i = 1; i <= n; i++) base[i] = base[i - 1] + a[i - 1];
                        t1 = new long[n + 2];
                        t2 = new long[n + 2];
                        List<Long> out = new ArrayList<>();
                        for (int[] e : events) {
                            if (e[0] == 1) {
                                add(e[1], e[3]);
                                add(e[2] + 1, -e[3]);
                            } else {
                                out.add(prefix(e[2]) - prefix(e[1] - 1));
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        int[][] events = new int[q][4];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            events[i][2] = ni();
                            if (events[i][0] == 1) events[i][3] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(a, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "5 4\n1 2 3 4 5\n2 1 5\n1 2 4 10\n2 1 3\n2 4 5",
            "4 4\n0 0 0 0\n1 1 4 3\n1 2 3 -1\n2 1 4\n2 2 2",
            "1 3\n5\n1 1 1 1000000\n2 1 1\n2 1 1",
            "6 5\n-3 -3 -3 -3 -3 -3\n2 1 6\n1 1 6 3\n2 1 6\n1 3 3 -1000000\n2 2 4",
            "3 5\n1000000000 1000000000 1000000000\n1 1 3 1000000\n1 1 3 1000000\n2 1 3\n1 2 2 -1000000\n2 1 3",
            "8 6\n1 1 1 1 1 1 1 1\n1 1 8 1\n1 3 6 2\n1 5 5 5\n2 1 8\n2 5 6\n2 7 8",
            "2 3\n7 -7\n2 1 2\n1 2 2 7\n2 2 2",
            "5 6\n10 20 30 40 50\n2 3 3\n1 1 1 -10\n1 5 5 -50\n2 1 5\n1 2 4 0\n2 2 4",
            "7 7\n0 0 0 0 0 0 0\n1 1 7 1\n1 2 6 1\n1 3 5 1\n1 4 4 1\n2 4 4\n2 1 7\n2 6 7",
        ],
        big=_ops_big_lazy,
    ),
    # ------------------------------------------------------------------ sparse table
    problem(
        id="cp-sparse-table-low-bridge",
        title="Lowest bridge on a stretch of highway",
        difficulty="easy",
        track="cp",
        patterns=["sparse-table", "prefix-sums"],
        related=["cp-ds-prefix-sparse"],
        statement="""
            A highway passes under `n` bridges, numbered 1 to `n` in driving order, and bridge `i` has a clearance of
            `h_i` centimetres. The bridges never change. A truck company sends `q` questions: "for a trip that passes
            under bridges `l` to `r`, what is the lowest clearance on the way?"

            Answer every question.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `h_1 … h_n`.
            Each of the next `q` lines has `l` and `r`.
        """,
        output_format="For each question, print the minimum of `h_l … h_r` on its own line.",
        constraints=["1 ≤ n, q ≤ 2·10^4", "-10^9 ≤ h_i ≤ 10^9 (some readings are offsets from a reference)", "1 ≤ l ≤ r ≤ n"],
        hints=[
            "The array never changes, so you can spend O(n log n) once to make each question O(1).",
            "Precompute the minimum of every block whose length is a power of two: `mn[k][i] = min(h[i … i + 2^k - 1])`, built from two blocks of half the length.",
            "Any range `l..r` is covered by two (possibly overlapping) blocks of length `2^k`, with `k = floor(log2(r - l + 1))`. Overlap is fine for a minimum.",
        ],
        approach="""
            A **sparse table** stores `mn[k][i]`, the minimum of the `2^k` values starting at `i`. Row 0 is the array
            itself, and `mn[k][i] = min(mn[k-1][i], mn[k-1][i + 2^(k-1)])`: two halves make the whole. There are
            about `log2 n` rows of length ≤ n, so the build is O(n log n).

            For a question `l..r`, let `len = r - l + 1` and `k = floor(log2 len)`. The block starting at `l` and
            the block ending at `r`, each of length `2^k`, together cover the whole range, because `2 · 2^k ≥ len`.
            They may overlap, but taking a value twice never changes a minimum, so the answer is
            `min(mn[k][l], mn[k][r - 2^k + 1])` in **O(1)**.

            This "overlap is harmless" trick works for min, max and gcd (idempotent operations), not for sums.
            Precompute `floor(log2)` for every length (or use `bit_length() - 1`, `__lg`, or
            `31 - Integer.numberOfLeadingZeros`) instead of calling a floating-point `log`, which can round wrongly.
        """,
        complexity="O(n log n + q) time, O(n log n) space",
        starter={
            "python": """
                import sys


                def solve(h: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    # For each (l, r) (1-based, inclusive) return min(h[l..r]).
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    h = [int(x) for x in data[2 : 2 + n]]
                    nums = data[2 + n :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(h, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // For each (l, r) (1-based, inclusive) return min(h[l..r]).
                vector<int> solve(const vector<int>& h, const vector<pair<int, int>>& queries) {
                    return vector<int>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> h(n);
                    for (auto& x : h) cin >> x;
                    vector<pair<int, int>> queries(q);
                    for (auto& [l, r] : queries) cin >> l >> r;
                    string out;
                    for (int v : solve(h, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // For each query {l, r} (1-based, inclusive) return min(h[l..r]).
                    static int[] solve(int[] h, int[][] queries) {
                        return new int[queries.length];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] h = new int[n];
                        for (int i = 0; i < n; i++) h[i] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(h, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(h: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    n = len(h)
                    mn = [h[:]]
                    k = 1
                    while (1 << k) <= n:
                        prev, half = mn[-1], 1 << (k - 1)
                        mn.append([min(prev[i], prev[i + half]) for i in range(n - (1 << k) + 1)])
                        k += 1
                    out = []
                    for l, r in queries:
                        l -= 1
                        k = (r - l).bit_length() - 1
                        row = mn[k]
                        out.append(min(row[l], row[r - (1 << k)]))
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    h = [int(x) for x in data[2 : 2 + n]]
                    nums = data[2 + n :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(h, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<int> solve(const vector<int>& h, const vector<pair<int, int>>& queries) {
                    int n = h.size();
                    vector<vector<int>> mn = {h};
                    for (int k = 1; (1 << k) <= n; k++) {
                        const auto& prev = mn.back();
                        vector<int> row(n - (1 << k) + 1);
                        for (int i = 0; i < (int)row.size(); i++) row[i] = min(prev[i], prev[i + (1 << (k - 1))]);
                        mn.push_back(move(row));
                    }
                    vector<int> out;
                    out.reserve(queries.size());
                    for (auto [l, r] : queries) {
                        l--;
                        int k = __lg(r - l);
                        out.push_back(min(mn[k][l], mn[k][r - (1 << k)]));
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> h(n);
                    for (auto& x : h) cin >> x;
                    vector<pair<int, int>> queries(q);
                    for (auto& [l, r] : queries) cin >> l >> r;
                    string out;
                    for (int v : solve(h, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] solve(int[] h, int[][] queries) {
                        int n = h.length;
                        int levels = 32 - Integer.numberOfLeadingZeros(n);
                        int[][] mn = new int[levels][];
                        mn[0] = h.clone();
                        for (int k = 1; k < levels; k++) {
                            int len = n - (1 << k) + 1, half = 1 << (k - 1);
                            mn[k] = new int[len];
                            for (int i = 0; i < len; i++) mn[k][i] = Math.min(mn[k - 1][i], mn[k - 1][i + half]);
                        }
                        int[] out = new int[queries.length];
                        for (int i = 0; i < queries.length; i++) {
                            int l = queries[i][0] - 1, r = queries[i][1];
                            int k = 31 - Integer.numberOfLeadingZeros(r - l);
                            out[i] = Math.min(mn[k][l], mn[k][r - (1 << k)]);
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] h = new int[n];
                        for (int i = 0; i < n; i++) h[i] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(h, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "7 4\n5 2 8 6 3 9 4\n1 3\n3 5\n4 7\n6 6",
            "6 5\n-1 -5 3 -5 2 0\n1 6\n3 3\n5 6\n1 1\n2 4",
            "1 1\n-7\n1 1",
            "5 3\n10 10 10 10 10\n1 5\n2 4\n3 3",
            "8 4\n1000000000 999999999 -1000000000 0 1 2 3 4\n1 2\n2 3\n4 8\n8 8",
            "4 6\n4 3 2 1\n1 4\n1 1\n1 2\n2 3\n3 4\n4 4",
            "9 3\n3 1 4 1 5 9 2 6 5\n5 9\n6 6\n1 9",
            "2 2\n8 -8\n1 2\n1 1",
            "16 3\n16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1\n1 16\n1 8\n9 15",
        ],
        big=_sparse_big,
    ),
    # ------------------------------------------------------------------ inversions
    problem(
        id="cp-count-inversions-merit-list",
        title="Out-of-order pairs in a merit list",
        difficulty="medium",
        track="cp",
        patterns=["fenwick-tree", "divide-and-conquer", "sorting"],
        related=["cp-ds-fenwick"],
        statement="""
            A coaching centre printed its merit list in roll-number order, next to each student's score. A parent
            wants to know how badly the scores are out of order: count the pairs of positions `i < j` where the
            earlier score is **strictly greater** than the later one, `a_i > a_j`.

            Equal scores never form such a pair.
        """,
        input_format="The first line has `n`. The second line has the `n` scores.",
        output_format="Print the number of pairs.",
        constraints=["1 ≤ n ≤ 10^5", "-10^9 ≤ a_i ≤ 10^9", "the answer can exceed 2^31, so use 64-bit integers"],
        hints=[
            "Checking every pair is O(n²), about 5·10^9 steps at the limit. Too slow.",
            "Walk from left to right. For the current score, you need to know how many earlier scores were strictly bigger. Which structure counts \"how many seen so far are > x\" quickly?",
            "Compress scores to ranks 1..m, then use a Fenwick tree of counts: the answer for position `j` is `j - (number of earlier ranks ≤ rank_j)`. Merge sort also works: count while merging.",
        ],
        approach="""
            Two standard O(n log n) ways:

            **Fenwick tree.** Replace each score by its rank among the distinct scores (coordinate compression), so
            ranks fit in `1..m`. Walk left to right keeping a Fenwick tree of how many times each rank has been
            seen. At position `j` (0-based), `j` scores came before; `prefix(rank_j)` of them are `≤ a_j`, so
            `j - prefix(rank_j)` are strictly greater. Add that to the answer, then record `rank_j`.

            **Merge sort.** Sort each half recursively, counting inversions inside them. While merging, whenever an
            element of the right half is taken before the remaining `k` elements of the left half, it is smaller
            than all `k` of them, so add `k`. Take the left element on ties so equal scores are not counted.

            Each is O(n log n) against O(n²) for all pairs.

            Traps: the count can reach about 5·10^9 (it's at most `n(n-1)/2`), which overflows 32-bit integers; and
            ties must not count, so use `≤` in the Fenwick formula (or take-left-on-tie in the merge).
        """,
        complexity="O(n log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int]) -> int:
                    # Return the number of pairs i < j with a[i] > a[j].
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the number of pairs i < j with a[i] > a[j].
                long long solve(const vector<int>& a) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    cout << solve(a) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the number of pairs i < j with a[i] > a[j].
                    static long solve(int[] a) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        System.out.println(solve(a));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int]) -> int:
                    rank = {v: i + 1 for i, v in enumerate(sorted(set(a)))}
                    m = len(rank)
                    tree = [0] * (m + 1)
                    total = 0
                    for j, v in enumerate(a):
                        r = rank[v]
                        i, not_bigger = r, 0
                        while i > 0:
                            not_bigger += tree[i]
                            i -= i & -i
                        total += j - not_bigger
                        while r <= m:
                            tree[r] += 1
                            r += r & -r
                    return total


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Merge sort that counts, for each right-half element, the left-half elements still waiting.
                long long sortCount(vector<int>& a, vector<int>& buf, int lo, int hi) {
                    if (hi - lo <= 1) return 0;
                    int mid = (lo + hi) / 2;
                    long long cnt = sortCount(a, buf, lo, mid) + sortCount(a, buf, mid, hi);
                    int i = lo, j = mid, k = lo;
                    while (i < mid && j < hi) {
                        if (a[i] <= a[j]) buf[k++] = a[i++];
                        else {
                            cnt += mid - i;
                            buf[k++] = a[j++];
                        }
                    }
                    while (i < mid) buf[k++] = a[i++];
                    while (j < hi) buf[k++] = a[j++];
                    copy(buf.begin() + lo, buf.begin() + hi, a.begin() + lo);
                    return cnt;
                }

                long long solve(const vector<int>& a) {
                    vector<int> v = a, buf(a.size());
                    return sortCount(v, buf, 0, v.size());
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    cout << solve(a) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long solve(int[] a) {
                        int n = a.length;
                        int[] sorted = a.clone();
                        Arrays.sort(sorted);
                        int m = 0;
                        for (int i = 0; i < n; i++) if (i == 0 || sorted[i] != sorted[i - 1]) sorted[m++] = sorted[i];
                        int[] tree = new int[m + 1];
                        long total = 0;
                        for (int j = 0; j < n; j++) {
                            int r = Arrays.binarySearch(sorted, 0, m, a[j]) + 1;
                            long notBigger = 0;
                            for (int i = r; i > 0; i -= i & -i) notBigger += tree[i];
                            total += j - notBigger;
                            for (; r <= m; r += r & -r) tree[r]++;
                        }
                        return total;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        System.out.println(solve(a));
                    }
                }
            """,
        },
        tests=[
            "5\n3 1 4 1 5",
            "4\n4 3 2 1",
            "1\n9",
            "5\n2 2 2 2 2",
            "6\n1 2 3 4 5 6",
            "6\n-1 -2 5 -3 0 0",
            "7\n1000000000 -1000000000 1000000000 -1000000000 0 0 1",
            "8\n5 1 5 1 5 1 5 1",
            "2\n2 1",
        ],
        big=_inv_big,
    ),
    # ------------------------------------------------------------------ DSU
    problem(
        id="cp-dsu-club-merges-sizes",
        title="Cricket clubs that keep merging",
        difficulty="medium",
        track="cp",
        patterns=["union-find"],
        related=["cp-ds-dsu"],
        statement="""
            A district has `n` players, numbered 1 to `n`, and at first every player is a one-person club. Clubs
            merge over the season. Process `q` events in order:

            - `1 a b`: the club of player `a` and the club of player `b` merge (nothing happens if they are already
              the same club).
            - `2 a`: print how many players are in player `a`'s club.
            - `3 a b`: print `YES` if players `a` and `b` are in the same club, otherwise `NO`.
        """,
        input_format="The first line has `n` and `q`. Each of the next `q` lines is one event as above.",
        output_format="For every event of type 2 or 3, print the answer on its own line.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ q ≤ 2·10^4", "1 ≤ a, b ≤ n (a may equal b)"],
        hints=[
            "Relabelling every member of a club on each merge can cost O(n) per merge.",
            "Give each club a leader. Every player points to someone in their club, and following the pointers reaches the leader.",
            "Disjoint set union: keep a size per leader, hang the smaller club under the larger one, and shorten paths while you look for a leader (path compression or path halving).",
        ],
        approach="""
            Use **disjoint set union (DSU)**. `parent[x]` points towards the leader of `x`'s club; a leader points to
            itself. `size[leader]` is the club size.

            - **find(x)**: follow parents to the leader. With *path halving* (`parent[x] = parent[parent[x]]` as you
              go) the paths stay very short.
            - **union(a, b)**: find both leaders; if they differ, attach the leader of the **smaller** club under
              the larger one and add the sizes.
            - Type 2 prints `size[find(a)]`; type 3 compares `find(a)` and `find(b)`.

            Union by size alone keeps every path O(log n); together with path compression each operation is
            *amortised* O(α(n)), the inverse Ackermann function, which is below 5 for any real input.

            Traps: only a **leader's** size is meaningful, so always read `size[find(a)]`, never `size[a]`; and when
            `a` and `b` are already together a merge must not add the size again. Write `find` iteratively in
            Python, since a long chain could blow the recursion limit before compression flattens it.
        """,
        complexity="O((n + q) α(n)) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(n: int, events: list[list[int]]) -> list[str]:
                    # events[k] is [1, a, b], [2, a] or [3, a, b]. Return the printed lines for types 2 and 3.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    pos = 2
                    events = []
                    for _ in range(q):
                        size = 2 if data[pos] == b"2" else 3
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(solve(n, events)))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // events[k] is {1, a, b}, {2, a, 0} or {3, a, b}. Return the printed lines for types 2 and 3.
                vector<string> solve(int n, const vector<array<int, 3>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<array<int, 3>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1];
                        e[2] = 0;
                        if (e[0] != 2) cin >> e[2];
                    }
                    string out;
                    for (auto& s : solve(n, events)) out += s + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // events[k] is {1, a, b}, {2, a, 0} or {3, a, b}. Return the printed lines for types 2 and 3.
                    static List<String> solve(int n, int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            if (events[i][0] != 2) events[i][2] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (String s : solve(n, events)) sb.append(s).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, events: list[list[int]]) -> list[str]:
                    parent = list(range(n + 1))
                    size = [1] * (n + 1)

                    def find(x: int) -> int:
                        while parent[x] != x:
                            parent[x] = parent[parent[x]]  # path halving
                            x = parent[x]
                        return x

                    out = []
                    for e in events:
                        if e[0] == 1:
                            ra, rb = find(e[1]), find(e[2])
                            if ra != rb:
                                if size[ra] < size[rb]:
                                    ra, rb = rb, ra
                                parent[rb] = ra
                                size[ra] += size[rb]
                        elif e[0] == 2:
                            out.append(str(size[find(e[1])]))
                        else:
                            out.append("YES" if find(e[1]) == find(e[2]) else "NO")
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    pos = 2
                    events = []
                    for _ in range(q):
                        size = 2 if data[pos] == b"2" else 3
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(solve(n, events)))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<string> solve(int n, const vector<array<int, 3>>& events) {
                    vector<int> parent(n + 1), sz(n + 1, 1);
                    iota(parent.begin(), parent.end(), 0);
                    auto find = [&](int x) {
                        while (parent[x] != x) x = parent[x] = parent[parent[x]];
                        return x;
                    };
                    vector<string> out;
                    for (auto& e : events) {
                        if (e[0] == 1) {
                            int ra = find(e[1]), rb = find(e[2]);
                            if (ra == rb) continue;
                            if (sz[ra] < sz[rb]) swap(ra, rb);
                            parent[rb] = ra;
                            sz[ra] += sz[rb];
                        } else if (e[0] == 2) {
                            out.push_back(to_string(sz[find(e[1])]));
                        } else {
                            out.push_back(find(e[1]) == find(e[2]) ? "YES" : "NO");
                        }
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<array<int, 3>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1];
                        e[2] = 0;
                        if (e[0] != 2) cin >> e[2];
                    }
                    string out;
                    for (auto& s : solve(n, events)) out += s + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] parent, size;

                    static int find(int x) {
                        while (parent[x] != x) {
                            parent[x] = parent[parent[x]];
                            x = parent[x];
                        }
                        return x;
                    }

                    static List<String> solve(int n, int[][] events) {
                        parent = new int[n + 1];
                        size = new int[n + 1];
                        for (int i = 0; i <= n; i++) {
                            parent[i] = i;
                            size[i] = 1;
                        }
                        List<String> out = new ArrayList<>();
                        for (int[] e : events) {
                            if (e[0] == 1) {
                                int ra = find(e[1]), rb = find(e[2]);
                                if (ra == rb) continue;
                                if (size[ra] < size[rb]) {
                                    int t = ra;
                                    ra = rb;
                                    rb = t;
                                }
                                parent[rb] = ra;
                                size[ra] += size[rb];
                            } else if (e[0] == 2) {
                                out.add(String.valueOf(size[find(e[1])]));
                            } else {
                                out.add(find(e[1]) == find(e[2]) ? "YES" : "NO");
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            if (events[i][0] != 2) events[i][2] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (String s : solve(n, events)) sb.append(s).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "5 6\n2 1\n1 1 2\n1 3 4\n3 1 3\n1 2 4\n2 3",
            "4 5\n1 1 2\n1 2 1\n2 2\n3 1 2\n3 3 4",
            "1 2\n2 1\n3 1 1",
            "6 7\n1 1 2\n1 3 4\n1 5 6\n1 2 3\n1 4 5\n2 6\n3 1 6",
            "3 3\n3 1 2\n2 2\n2 3",
            "8 8\n1 1 2\n1 3 4\n1 1 3\n1 5 6\n2 4\n2 6\n1 6 2\n2 8",
            "5 5\n1 5 4\n1 4 3\n1 3 2\n2 2\n3 1 5",
            "10 5\n1 1 10\n1 10 1\n1 7 7\n2 1\n2 10",
        ],
        big=_dsu_big,
    ),
    # ------------------------------------------------------------------ k-th with BIT
    problem(
        id="cp-kth-smallest-token-pool",
        title="K-th smallest token in a changing pool",
        difficulty="medium",
        track="cp",
        patterns=["fenwick-tree", "binary-search"],
        related=["cp-ds-fenwick", "cp-ds-ordered"],
        statement="""
            A railway reservation counter hands out waiting-list tokens. Each token carries a number from 1 to
            10^6, and the same number can be in the pool more than once. The pool starts empty. Process `q` events:

            - `1 x`: a token with number `x` is added to the pool.
            - `2 x`: one token with number `x` is removed. If the pool has no token `x`, nothing happens.
            - `3 k`: print the `k`-th smallest number in the pool (counting copies separately), or `-1` if the pool
              holds fewer than `k` tokens.
        """,
        input_format="The first line has `q`. Each of the next `q` lines is one event as above.",
        output_format="For every event of type 3, print the answer on its own line.",
        constraints=["1 ≤ q ≤ 3·10^4", "1 ≤ x ≤ 10^6", "1 ≤ k ≤ 10^5"],
        hints=[
            "Keeping a sorted list costs O(n) per insert or delete. The values are small (≤ 10^6), so think of a count per value.",
            "With a Fenwick tree of counts, `prefix(v)` tells you how many tokens are ≤ v. The answer is the smallest `v` with `prefix(v) ≥ k`. You could binary search on `v`, but that is O(log² V).",
            "Descend the Fenwick tree directly: try powers of two from the largest down, and step forward whenever the block you would skip still has fewer than `k` tokens.",
        ],
        approach="""
            Keep `cnt[v]`, the number of tokens with number `v`, in a **Fenwick tree** over `1..10^6`. Adding and
            removing are point updates of `+1` / `-1` (check `cnt[v] > 0` before removing, using a plain array).

            For the `k`-th smallest you want the smallest `v` with `prefix(v) ≥ k`. Instead of binary searching on
            `v` (O(log² V)), **walk down the tree**: start at `pos = 0`, and for `step = 2^19, 2^18, …, 1`, if
            `pos + step ≤ V` and `tree[pos + step] < k`, then the whole block `pos+1 … pos+step` holds fewer than `k`
            tokens, so skip it: `k -= tree[pos + step]` and `pos += step`. At the end `pos + 1` is the answer. This
            works because `tree[pos + step]` is exactly the count of the block right after `pos` when `pos` is a
            multiple of `2·step`. Each query is **O(log V)**.

            Check the pool size first (keep a running total): if it is below `k`, print `-1`.

            Traps: removing a number that isn't there must change nothing; and `k` can exceed the pool size.
        """,
        complexity="O(q log V) time with V = 10^6, O(V) space",
        starter={
            "python": """
                import sys


                def solve(events: list[tuple[int, int]]) -> list[int]:
                    # Return the answers to the type-3 events, in order.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    events = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(q)]
                    print("\\n".join(map(str, solve(events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the answers to the type-3 events, in order.
                vector<int> solve(const vector<pair<int, int>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<pair<int, int>> events(q);
                    for (auto& [t, x] : events) cin >> t >> x;
                    string out;
                    for (int v : solve(events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the answers to the type-3 events, in order.
                    static List<Integer> solve(int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int q = ni();
                        int[][] events = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys

                V = 10**6


                def solve(events: list[tuple[int, int]]) -> list[int]:
                    tree = [0] * (V + 1)
                    cnt = [0] * (V + 1)
                    total = 0
                    top = 1 << (V.bit_length() - 1)
                    out = []
                    for t, x in events:
                        if t == 3:
                            if x > total:
                                out.append(-1)
                                continue
                            pos, k, step = 0, x, top
                            while step:
                                nxt = pos + step
                                if nxt <= V and tree[nxt] < k:
                                    k -= tree[nxt]
                                    pos = nxt
                                step >>= 1
                            out.append(pos + 1)
                            continue
                        if t == 1:
                            d = 1
                        elif cnt[x] > 0:
                            d = -1
                        else:
                            continue
                        cnt[x] += d
                        total += d
                        while x <= V:
                            tree[x] += d
                            x += x & -x
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    events = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(q)]
                    print("\\n".join(map(str, solve(events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<int> solve(const vector<pair<int, int>>& events) {
                    const int V = 1000000;
                    vector<int> tree(V + 1, 0), cnt(V + 1, 0);
                    int total = 0, top = 1 << __lg(V);
                    vector<int> out;
                    for (auto [t, x] : events) {
                        if (t == 3) {
                            if (x > total) { out.push_back(-1); continue; }
                            int pos = 0, k = x;
                            for (int step = top; step > 0; step >>= 1) {
                                if (pos + step <= V && tree[pos + step] < k) {
                                    pos += step;
                                    k -= tree[pos];
                                }
                            }
                            out.push_back(pos + 1);
                            continue;
                        }
                        int d;
                        if (t == 1) d = 1;
                        else if (cnt[x] > 0) d = -1;
                        else continue;
                        cnt[x] += d;
                        total += d;
                        for (; x <= V; x += x & -x) tree[x] += d;
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<pair<int, int>> events(q);
                    for (auto& [t, x] : events) cin >> t >> x;
                    string out;
                    for (int v : solve(events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static List<Integer> solve(int[][] events) {
                        final int V = 1000000;
                        int[] tree = new int[V + 1], cnt = new int[V + 1];
                        int total = 0, top = Integer.highestOneBit(V);
                        List<Integer> out = new ArrayList<>();
                        for (int[] e : events) {
                            int t = e[0], x = e[1];
                            if (t == 3) {
                                if (x > total) {
                                    out.add(-1);
                                    continue;
                                }
                                int pos = 0, k = x;
                                for (int step = top; step > 0; step >>= 1) {
                                    if (pos + step <= V && tree[pos + step] < k) {
                                        pos += step;
                                        k -= tree[pos];
                                    }
                                }
                                out.add(pos + 1);
                                continue;
                            }
                            int d;
                            if (t == 1) d = 1;
                            else if (cnt[x] > 0) d = -1;
                            else continue;
                            cnt[x] += d;
                            total += d;
                            for (; x <= V; x += x & -x) tree[x] += d;
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int q = ni();
                        int[][] events = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "6\n1 5\n1 2\n1 9\n3 2\n2 5\n3 2",
            "5\n1 4\n1 4\n3 2\n2 4\n3 2",
            "1\n3 1",
            "7\n1 1000000\n1 1\n3 1\n3 2\n3 3\n2 7\n3 2",
            "8\n1 3\n1 3\n1 3\n2 3\n3 1\n3 2\n3 3\n2 3",
            "6\n1 10\n1 20\n1 30\n3 3\n2 30\n3 3",
            "9\n1 5\n1 1\n1 4\n1 2\n1 3\n3 1\n3 3\n3 5\n3 6",
            "4\n2 1\n1 1\n3 1\n2 1",
            "7\n1 524288\n1 524289\n1 524287\n3 1\n3 2\n3 3\n3 100000",
        ],
        big=_kth_big,
    ),
    # ------------------------------------------------------------------ distinct in range (offline)
    problem(
        id="cp-distinct-sweets-offline",
        title="Different sweets on a stretch of the counter",
        difficulty="hard",
        track="cp",
        patterns=["fenwick-tree", "offline-queries", "sorting"],
        related=["cp-adv-offline", "cp-ds-fenwick"],
        statement="""
            A sweet shop lays out `n` trays in a row, numbered 1 to `n`; tray `i` holds sweet type `c_i` (types are
            just numbers, and the same type can appear on many trays). Customers ask `q` questions: "if I look at
            trays `l` to `r`, how many **different** types of sweet will I see?"

            The trays never change. Answer every question in the order asked.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `c_1 … c_n`.
            Each of the next `q` lines has `l` and `r`.
        """,
        output_format="For each question, print the number of distinct types on trays `l..r`, one per line.",
        constraints=["1 ≤ n, q ≤ 1.5·10^4", "1 ≤ c_i ≤ 10^9", "1 ≤ l ≤ r ≤ n"],
        hints=[
            "Answering each question with a fresh set costs O(n) each. You are allowed to answer the questions in any order you like, as long as you print them in the original order.",
            "Sort the questions by their right end `r`. Sweep the trays left to right; when you reach tray `r`, answer every question that ends there.",
            "During the sweep, mark only the **latest** tray of each type with a 1 (unmark its previous tray). Then the answer for `l..r` is the number of marks in `l..r`, a Fenwick range sum.",
        ],
        approach="""
            This is a classic **offline** trick: because the array is fixed, we can reorder the questions.

            Sort questions by right end `r`. Sweep `i = 1 … n`, keeping a Fenwick tree `mark` where position `j` is 1
            exactly when tray `j` is the **last** occurrence of its type among trays `1..i`. When tray `i` (type
            `c`) arrives: if `c` was last seen at `p`, set `mark[p] = 0`; then set `mark[i] = 1` and remember
            `last[c] = i`.

            Now take every question with `r = i`. Each type that appears in `l..r` has its last occurrence (up to
            `r`) somewhere in `l..r`, and a type that doesn't appear there has its last occurrence before `l` (or
            none). So the number of marks in `l..r` is exactly the number of distinct types. That's
            `prefix(r) - prefix(l - 1)`.

            Each tray costs at most two Fenwick updates and each question two prefix sums: **O((n + q) log n)**.
            Store answers by the question's original index and print them in order.

            Traps: forgetting to un-mark the previous occurrence (that counts duplicates); and type numbers up to
            10^9 need a hash map for `last`, not an array.
        """,
        complexity="O((n + q) log n) time, O(n + q) space",
        starter={
            "python": """
                import sys


                def solve(c: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    # For each (l, r) (1-based, inclusive) return the number of distinct values in c[l..r].
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    c = [int(x) for x in data[2 : 2 + n]]
                    nums = data[2 + n :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(c, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // For each (l, r) (1-based, inclusive) return the number of distinct values in c[l..r].
                vector<int> solve(const vector<int>& c, const vector<pair<int, int>>& queries) {
                    return vector<int>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> c(n);
                    for (auto& x : c) cin >> x;
                    vector<pair<int, int>> queries(q);
                    for (auto& [l, r] : queries) cin >> l >> r;
                    string out;
                    for (int v : solve(c, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // For each query {l, r} (1-based, inclusive) return the number of distinct values in c[l..r].
                    static int[] solve(int[] c, int[][] queries) {
                        return new int[queries.length];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] c = new int[n];
                        for (int i = 0; i < n; i++) c[i] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(c, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(c: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    n = len(c)
                    tree = [0] * (n + 1)

                    def add(i: int, d: int) -> None:
                        while i <= n:
                            tree[i] += d
                            i += i & -i

                    def prefix(i: int) -> int:
                        s = 0
                        while i > 0:
                            s += tree[i]
                            i -= i & -i
                        return s

                    by_right: list[list[int]] = [[] for _ in range(n + 1)]
                    for idx, (_, r) in enumerate(queries):
                        by_right[r].append(idx)
                    ans = [0] * len(queries)
                    last: dict[int, int] = {}
                    for i in range(1, n + 1):
                        v = c[i - 1]
                        if v in last:
                            add(last[v], -1)
                        last[v] = i
                        add(i, 1)
                        for idx in by_right[i]:
                            ans[idx] = prefix(i) - prefix(queries[idx][0] - 1)
                    return ans


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    c = [int(x) for x in data[2 : 2 + n]]
                    nums = data[2 + n :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(c, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<int> solve(const vector<int>& c, const vector<pair<int, int>>& queries) {
                    int n = c.size(), q = queries.size();
                    vector<int> tree(n + 1, 0);
                    auto add = [&](int i, int d) { for (; i <= n; i += i & -i) tree[i] += d; };
                    auto prefix = [&](int i) { int s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; };
                    vector<int> order(q);
                    iota(order.begin(), order.end(), 0);
                    sort(order.begin(), order.end(), [&](int x, int y) { return queries[x].second < queries[y].second; });
                    vector<int> ans(q);
                    unordered_map<int, int> last;
                    last.reserve(n * 2);
                    int k = 0;
                    for (int i = 1; i <= n; i++) {
                        auto it = last.find(c[i - 1]);
                        if (it != last.end()) add(it->second, -1);
                        last[c[i - 1]] = i;
                        add(i, 1);
                        for (; k < q && queries[order[k]].second == i; k++) {
                            ans[order[k]] = prefix(i) - prefix(queries[order[k]].first - 1);
                        }
                    }
                    return ans;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> c(n);
                    for (auto& x : c) cin >> x;
                    vector<pair<int, int>> queries(q);
                    for (auto& [l, r] : queries) cin >> l >> r;
                    string out;
                    for (int v : solve(c, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int n;
                    static int[] tree;

                    static void add(int i, int d) {
                        for (; i <= n; i += i & -i) tree[i] += d;
                    }

                    static int prefix(int i) {
                        int s = 0;
                        for (; i > 0; i -= i & -i) s += tree[i];
                        return s;
                    }

                    static int[] solve(int[] c, int[][] queries) {
                        n = c.length;
                        int q = queries.length;
                        tree = new int[n + 1];
                        Integer[] order = new Integer[q];
                        for (int i = 0; i < q; i++) order[i] = i;
                        Arrays.sort(order, (x, y) -> Integer.compare(queries[x][1], queries[y][1]));
                        int[] ans = new int[q];
                        HashMap<Integer, Integer> last = new HashMap<>();
                        int k = 0;
                        for (int i = 1; i <= n; i++) {
                            Integer p = last.put(c[i - 1], i);
                            if (p != null) add(p, -1);
                            add(i, 1);
                            for (; k < q && queries[order[k]][1] == i; k++) {
                                ans[order[k]] = prefix(i) - prefix(queries[order[k]][0] - 1);
                            }
                        }
                        return ans;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] c = new int[n];
                        for (int i = 0; i < n; i++) c[i] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(c, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "6 3\n1 2 1 3 2 2\n1 3\n2 5\n4 6",
            "7 5\n3 1 4 1 5 9 2\n1 7\n2 4\n4 4\n1 4\n3 6",
            "1 1\n100\n1 1",
            "5 2\n7 7 7 7 7\n1 5\n3 3",
            "5 4\n1 2 3 4 5\n1 5\n2 4\n5 5\n1 1",
            "8 4\n1000000000 1 1000000000 1 5 5 1 1000000000\n1 8\n3 4\n5 6\n2 7",
            "6 3\n4 4 1 1 4 4\n1 2\n2 3\n1 6",
            "4 4\n2 1 2 1\n1 4\n1 2\n2 3\n3 4",
            "6 4\n5 6 5 6 5 6\n2 2\n1 6\n2 5\n2 2",
        ],
        big=_distinct_big,
    ),
    # ------------------------------------------------------------------ 2D prefix sums
    problem(
        id="cp-2d-prefix-orchard-yield",
        title="Mango yield of a rectangular plot",
        difficulty="easy",
        track="cp",
        patterns=["prefix-sums", "matrix"],
        related=["cp-ds-prefix-sparse"],
        statement="""
            An orchard is a grid of `n` rows and `m` columns of mango trees. Each tree's yield this season (in crates)
            is a single digit from 0 to 9. A buyer asks `q` questions of the form "how many crates would I get if I
            bought every tree in the rectangle from row `r1`, column `c1` to row `r2`, column `c2` (inclusive)?"

            Answer every question.
        """,
        input_format="""
            The first line has `n` and `m`. The next `n` lines each have a string of `m` digits (the yields of one row,
            with no spaces). The next line has `q`, then `q` lines each have `r1 c1 r2 c2`.
        """,
        output_format="For each question, print the total yield of the rectangle on its own line.",
        constraints=["1 ≤ n, m ≤ 300", "1 ≤ q ≤ 10^4", "1 ≤ r1 ≤ r2 ≤ n, 1 ≤ c1 ≤ c2 ≤ m"],
        hints=[
            "Adding up the rectangle cell by cell is O(n·m) per question, up to 9·10^8 steps over all questions.",
            "Let `P[i][j]` be the total of the rectangle from the top-left corner to `(i, j)`. You can fill `P` row by row in O(n·m).",
            "Any rectangle is `P[r2][c2] - P[r1-1][c2] - P[r2][c1-1] + P[r1-1][c1-1]` (inclusion-exclusion: the top-left corner was subtracted twice).",
        ],
        approach="""
            Build a **2D prefix sum** with an extra zero row and column: `P[i][j]` is the total of all cells in rows
            `1..i` and columns `1..j`. It satisfies

            `P[i][j] = grid[i][j] + P[i-1][j] + P[i][j-1] - P[i-1][j-1]`,

            because the two neighbouring prefixes overlap in the block `P[i-1][j-1]`, which would otherwise be
            counted twice. Filling it takes O(n·m).

            A query rectangle is then four lookups:

            `P[r2][c2] - P[r1-1][c2] - P[r2][c1-1] + P[r1-1][c1-1]`.

            Take the big prefix, cut off the strip above the rectangle and the strip to its left; the corner block
            above-left was cut twice, so add it back once. Each query is **O(1)**.

            The extra zero row and column (1-based `P`) mean `r1 = 1` or `c1 = 1` need no special case. The grid
            arrives as strings of digits, so convert each character with `ord(ch) - ord('0')` (or `ch - '0'`), not
            by splitting on spaces.
        """,
        complexity="O(n·m + q) time, O(n·m) space",
        starter={
            "python": """
                import sys


                def solve(grid: list[str], queries: list[tuple[int, int, int, int]]) -> list[int]:
                    # For each (r1, c1, r2, c2) (1-based, inclusive) return the sum of the digits in that rectangle.
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, m = int(data[0]), int(data[1])
                    grid = data[2 : 2 + n]
                    q = int(data[2 + n])
                    nums = list(map(int, data[3 + n : 3 + n + 4 * q]))
                    queries = [tuple(nums[4 * i : 4 * i + 4]) for i in range(q)]
                    print("\\n".join(map(str, solve(grid, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // For each {r1, c1, r2, c2} (1-based, inclusive) return the sum of the digits in that rectangle.
                vector<long long> solve(const vector<string>& grid, const vector<array<int, 4>>& queries) {
                    return vector<long long>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m, q;
                    cin >> n >> m;
                    vector<string> grid(n);
                    for (auto& row : grid) cin >> row;
                    cin >> q;
                    vector<array<int, 4>> queries(q);
                    for (auto& x : queries) cin >> x[0] >> x[1] >> x[2] >> x[3];
                    string out;
                    for (long long v : solve(grid, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // For each {r1, c1, r2, c2} (1-based, inclusive) return the sum of the digits in that rectangle.
                    static long[] solve(String[] grid, int[][] queries) {
                        return new long[queries.length];
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        int n = Integer.parseInt(st.nextToken()), m = Integer.parseInt(st.nextToken());
                        String[] grid = new String[n];
                        for (int i = 0; i < n; i++) grid[i] = br.readLine().trim();
                        int q = Integer.parseInt(br.readLine().trim());
                        int[][] queries = new int[q][4];
                        for (int i = 0; i < q; i++) {
                            st = new StringTokenizer(br.readLine());
                            for (int j = 0; j < 4; j++) queries[i][j] = Integer.parseInt(st.nextToken());
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(grid, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(grid: list[str], queries: list[tuple[int, int, int, int]]) -> list[int]:
                    n, m = len(grid), len(grid[0])
                    P = [[0] * (m + 1) for _ in range(n + 1)]
                    for i in range(1, n + 1):
                        row, up, cur = grid[i - 1], P[i - 1], P[i]
                        run = 0  # running total of this row
                        for j in range(1, m + 1):
                            run += ord(row[j - 1]) - 48
                            cur[j] = up[j] + run
                    return [P[r2][c2] - P[r1 - 1][c2] - P[r2][c1 - 1] + P[r1 - 1][c1 - 1] for r1, c1, r2, c2 in queries]


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, m = int(data[0]), int(data[1])
                    grid = data[2 : 2 + n]
                    q = int(data[2 + n])
                    nums = list(map(int, data[3 + n : 3 + n + 4 * q]))
                    queries = [tuple(nums[4 * i : 4 * i + 4]) for i in range(q)]
                    print("\\n".join(map(str, solve(grid, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<long long> solve(const vector<string>& grid, const vector<array<int, 4>>& queries) {
                    int n = grid.size(), m = grid[0].size();
                    vector<vector<long long>> P(n + 1, vector<long long>(m + 1, 0));
                    for (int i = 1; i <= n; i++)
                        for (int j = 1; j <= m; j++)
                            P[i][j] = (grid[i - 1][j - 1] - '0') + P[i - 1][j] + P[i][j - 1] - P[i - 1][j - 1];
                    vector<long long> out;
                    out.reserve(queries.size());
                    for (auto [r1, c1, r2, c2] : queries)
                        out.push_back(P[r2][c2] - P[r1 - 1][c2] - P[r2][c1 - 1] + P[r1 - 1][c1 - 1]);
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m, q;
                    cin >> n >> m;
                    vector<string> grid(n);
                    for (auto& row : grid) cin >> row;
                    cin >> q;
                    vector<array<int, 4>> queries(q);
                    for (auto& x : queries) cin >> x[0] >> x[1] >> x[2] >> x[3];
                    string out;
                    for (long long v : solve(grid, queries)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long[] solve(String[] grid, int[][] queries) {
                        int n = grid.length, m = grid[0].length();
                        long[][] P = new long[n + 1][m + 1];
                        for (int i = 1; i <= n; i++)
                            for (int j = 1; j <= m; j++)
                                P[i][j] = (grid[i - 1].charAt(j - 1) - '0') + P[i - 1][j] + P[i][j - 1] - P[i - 1][j - 1];
                        long[] out = new long[queries.length];
                        for (int k = 0; k < queries.length; k++) {
                            int r1 = queries[k][0], c1 = queries[k][1], r2 = queries[k][2], c2 = queries[k][3];
                            out[k] = P[r2][c2] - P[r1 - 1][c2] - P[r2][c1 - 1] + P[r1 - 1][c1 - 1];
                        }
                        return out;
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        int n = Integer.parseInt(st.nextToken()), m = Integer.parseInt(st.nextToken());
                        String[] grid = new String[n];
                        for (int i = 0; i < n; i++) grid[i] = br.readLine().trim();
                        int q = Integer.parseInt(br.readLine().trim());
                        int[][] queries = new int[q][4];
                        for (int i = 0; i < q; i++) {
                            st = new StringTokenizer(br.readLine());
                            for (int j = 0; j < 4; j++) queries[i][j] = Integer.parseInt(st.nextToken());
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(grid, queries)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "3 4\n1234\n5678\n9012\n3\n1 1 2 2\n2 2 3 4\n1 1 3 4",
            "4 5\n10101\n01010\n10101\n01010\n4\n1 1 4 5\n1 1 1 5\n2 2 3 3\n4 5 4 5",
            "1 1\n9\n1\n1 1 1 1",
            "2 2\n00\n00\n2\n1 1 2 2\n2 1 2 1",
            "3 3\n999\n999\n999\n2\n1 1 3 3\n2 2 2 2",
            "2 6\n123456\n654321\n3\n1 3 2 4\n1 6 2 6\n2 1 2 6",
            "5 1\n1\n2\n3\n4\n5\n2\n2 1 4 1\n1 1 5 1",
            "1 5\n50505\n2\n1 2 1 4\n1 1 1 5",
        ],
        big=_grid_big,
    ),
    # ------------------------------------------------------------------ sliding window median
    problem(
        id="cp-sliding-median-onion-prices",
        title="Running median of onion prices",
        difficulty="medium",
        track="cp",
        patterns=["fenwick-tree", "heap", "sliding-window"],
        related=["cp-ds-ordered", "cp-ds-fenwick"],
        statement="""
            A mandi records the onion price (in rupees per quintal, measured against a reference, so it can be
            negative) for `n` days in a row. A news channel shows a "typical price" for every block of `k`
            consecutive days: the **median** of the `k` prices in the block.

            When `k` is even, use the lower middle: the median is always the `((k + 1) div 2)`-th smallest value of
            the block (counting equal prices separately). Print the median for every block, from the block that
            starts on day 1 to the block that ends on day `n`.
        """,
        input_format="The first line has `n` and `k`. The second line has the `n` prices.",
        output_format="Print `n - k + 1` medians on one line, separated by spaces.",
        constraints=["1 ≤ k ≤ n ≤ 4·10^4", "-10^9 ≤ price ≤ 10^9"],
        hints=[
            "Sorting every block costs O(k log k) per block, which is too slow when both `k` and `n - k` are large.",
            "Moving to the next block removes one price and adds one. You need a structure that supports insert, delete and \"give me the t-th smallest\".",
            "Compress prices to ranks, keep a Fenwick tree of counts and walk it to find the t-th smallest (O(log n)). Two heaps or two balanced multisets work too.",
        ],
        approach="""
            Slide a window of size `k` and keep the window's prices in a structure that supports **insert**,
            **delete** and **t-th smallest**, with `t = (k + 1) div 2`.

            **Fenwick tree over ranks.** Compress the prices to ranks `1..m`. Keep `count[rank]` in a Fenwick tree.
            Insert/delete are `±1` point updates. For the `t`-th smallest, walk down the tree: from `pos = 0`, try
            steps `2^j` from large to small and advance whenever the block you would skip holds fewer than `t`
            values (subtracting its count). The final `pos + 1` is the rank of the median; map it back to the price.
            Each step is O(log m).

            **Two multisets / two heaps** also work: a "low" half holding the smallest `t` prices and a "high" half
            with the rest, rebalanced after each move; the median is the largest of the low half. Heaps need lazy
            deletion, which is fiddlier.

            The first window takes `k` inserts; each later window is one delete and one insert, then one query:
            **O(n log n)** overall.

            Traps: remove the price **leaving** the window (`a[i - k]`) before asking for the median of the new
            one; and equal prices must be counted separately, which a count per rank handles naturally.
        """,
        complexity="O(n log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int], k: int) -> list[int]:
                    # Return the lower median of every window of k consecutive values, left to right.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    print(" ".join(map(str, solve(a, k))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the lower median of every window of k consecutive values, left to right.
                vector<int> solve(const vector<int>& a, int k) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    string out;
                    for (int v : solve(a, k)) out += to_string(v) + ' ';
                    cout << out << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the lower median of every window of k consecutive values, left to right.
                    static int[] solve(int[] a, int k) {
                        return new int[0];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), k = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(a, k)) sb.append(v).append(' ');
                        System.out.println(sb.toString().trim());
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int], k: int) -> list[int]:
                    vals = sorted(set(a))
                    rank = {v: i + 1 for i, v in enumerate(vals)}
                    m = len(vals)
                    tree = [0] * (m + 1)
                    top = 1 << (m.bit_length() - 1)
                    t = (k + 1) // 2

                    def add(i: int, d: int) -> None:
                        while i <= m:
                            tree[i] += d
                            i += i & -i

                    def kth(need: int) -> int:
                        pos, step = 0, top
                        while step:
                            nxt = pos + step
                            if nxt <= m and tree[nxt] < need:
                                need -= tree[nxt]
                                pos = nxt
                            step >>= 1
                        return vals[pos]  # rank pos + 1 is vals[pos]

                    out = []
                    for i, v in enumerate(a):
                        add(rank[v], 1)
                        if i >= k:
                            add(rank[a[i - k]], -1)
                        if i >= k - 1:
                            out.append(kth(t))
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    print(" ".join(map(str, solve(a, k))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Two multisets: `low` holds the t smallest values of the window, `high` the rest.
                vector<int> solve(const vector<int>& a, int k) {
                    int t = (k + 1) / 2;
                    multiset<int> low, high;
                    auto rebalance = [&]() {
                        while ((int)low.size() > t) {
                            high.insert(*prev(low.end()));
                            low.erase(prev(low.end()));
                        }
                        while ((int)low.size() < t && !high.empty()) {
                            low.insert(*high.begin());
                            high.erase(high.begin());
                        }
                    };
                    vector<int> out;
                    for (int i = 0; i < (int)a.size(); i++) {
                        if (low.empty() || a[i] <= *prev(low.end())) low.insert(a[i]);
                        else high.insert(a[i]);
                        if (i >= k) {
                            int old = a[i - k];
                            auto it = low.find(old);
                            if (it != low.end()) low.erase(it);
                            else high.erase(high.find(old));
                        }
                        rebalance();
                        if (i >= k - 1) out.push_back(*prev(low.end()));
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    string out;
                    for (int v : solve(a, k)) out += to_string(v) + ' ';
                    cout << out << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int m;
                    static int[] tree;

                    static void add(int i, int d) {
                        for (; i <= m; i += i & -i) tree[i] += d;
                    }

                    static int[] solve(int[] a, int k) {
                        int n = a.length;
                        int[] vals = a.clone();
                        Arrays.sort(vals);
                        m = 0;
                        for (int i = 0; i < n; i++) if (i == 0 || vals[i] != vals[i - 1]) vals[m++] = vals[i];
                        int[] rank = new int[n];
                        for (int i = 0; i < n; i++) rank[i] = Arrays.binarySearch(vals, 0, m, a[i]) + 1;
                        tree = new int[m + 1];
                        int top = Integer.highestOneBit(m), t = (k + 1) / 2;
                        int[] out = new int[n - k + 1];
                        for (int i = 0; i < n; i++) {
                            add(rank[i], 1);
                            if (i >= k) add(rank[i - k], -1);
                            if (i >= k - 1) {
                                int pos = 0, need = t;
                                for (int step = top; step > 0; step >>= 1) {
                                    if (pos + step <= m && tree[pos + step] < need) {
                                        pos += step;
                                        need -= tree[pos];
                                    }
                                }
                                out[i - k + 1] = vals[pos];
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), k = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        StringBuilder sb = new StringBuilder();
                        for (int v : solve(a, k)) sb.append(v).append(' ');
                        System.out.println(sb.toString().trim());
                    }
                }
            """,
        },
        tests=[
            "7 3\n5 1 4 2 8 6 3",
            "6 4\n1 3 3 7 2 5",
            "1 1\n42",
            "5 1\n3 -1 4 -1 5",
            "5 5\n9 8 7 6 5",
            "6 2\n-1000000000 1000000000 0 0 -5 5",
            "8 3\n2 2 2 2 2 2 2 2",
            "9 4\n10 1 9 2 8 3 7 4 6",
            "10 6\n1 2 3 4 5 6 7 8 9 10",
        ],
        big=_median_big,
    ),
]

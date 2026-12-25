"""Contest graphs and trees: LCA, Euler tours, shortest-path counting, 0-1 BFS, SCC, bridges, DAG DP, MST, matching."""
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


def _deep_parents(rnd, n):
    par = [0, 0]
    for v in range(2, n + 1):
        par.append(v - 1 if rnd.random() < 0.9 else rnd.randint(1, v - 1))
    # relabel so parents are not always smaller than children
    perm = list(range(2, n + 1))
    rnd.shuffle(perm)
    label = [0, 1] + perm
    new_par = [0] * (n + 1)
    for v in range(2, n + 1):
        new_par[label[v]] = label[par[v]]
    return new_par


def _lca_big():
    rnd = random.Random(1901)
    n, q = 25_000, 10_000
    par = _deep_parents(rnd, n)
    lines = [f"{n} {q}", " ".join(map(str, par[2:]))]
    for _ in range(q):
        lines.append(f"{rnd.randint(1, n)} {rnd.randint(1, n)}")
    return ["\n".join(lines)]


def _subtree_big():
    rnd = random.Random(1902)
    n, q = 15_000, 10_000
    par = _deep_parents(rnd, n)
    vals = [rnd.randint(0, 9999) for _ in range(n)]
    lines = [f"{n} {q}", " ".join(map(str, par[2:])), " ".join(map(str, vals))]
    for i in range(q):
        if i % 2:
            lines.append(f"1 {rnd.randint(1, n)} {rnd.randint(0, 9999)}")
        else:
            lines.append(f"2 {rnd.randint(1, 50)}")
    return ["\n".join(lines)]


def _diameter_big():
    rnd = random.Random(1903)
    n = 20_000
    par = _deep_parents(rnd, n)
    lines = [str(n)] + [f"{v} {par[v]} {rnd.randint(1, 999)}" for v in range(2, n + 1)]
    return ["\n".join(lines)]


def _routes_big():
    rnd = random.Random(1904)
    # layered graph: every route goes through one node per layer, so the count is 4^layers (mod p)
    layers, width = 1200, 4
    n = layers * width + 2
    edges = []
    for x in range(width):
        edges.append((1, 2 + x, 1))
    for L in range(layers - 1):
        for x in range(width):
            for y in range(width):
                edges.append((2 + L * width + x, 2 + (L + 1) * width + y, 1))
    for x in range(width):
        edges.append((2 + (layers - 1) * width + x, n, 1))
    rnd.shuffle(edges)
    first = [f"{n} {len(edges)}"] + [f"{u} {v} {w}" for u, v, w in edges]
    n2, m2 = 10_000, 20_000
    e2 = [(rnd.randint(1, n2), rnd.randint(1, n2), rnd.randint(1, 20)) for _ in range(m2 - n2 + 1)]
    e2 += [(v, rnd.randint(max(1, v - 30), v - 1), rnd.randint(1, 20)) for v in range(2, n2 + 1)]
    second = [f"{n2} {len(e2)}"] + [f"{u} {v} {w}" for u, v, w in e2]
    return ["\n".join(first), "\n".join(second)]


def _walls_big():
    rnd = random.Random(1905)
    n = m = 400
    g = [["#" if rnd.random() < 0.45 else "." for _ in range(m)] for _ in range(n)]
    g[0][0] = g[n - 1][m - 1] = "."
    return [f"{n} {m}\n" + "\n".join("".join(r) for r in g)]


def _scc_big():
    rnd = random.Random(1906)
    n = 20_000
    edges = [(v, v + 1) for v in range(1, n)] + [(n, 1)]  # one long cycle: deep DFS
    first = [f"{n} {len(edges)}"] + [f"{u} {v}" for u, v in edges]
    m2 = 25_000
    e2 = [(rnd.randint(1, n), rnd.randint(1, n)) for _ in range(m2)]
    second = [f"{n} {m2}"] + [f"{u} {v}" for u, v in e2]
    return ["\n".join(first), "\n".join(second)]


def _bridges_big():
    rnd = random.Random(1907)
    n = 20_000
    edges = {(v, v + 1) for v in range(1, n)}  # a long path: deep DFS
    while len(edges) < 25_000:
        u = rnd.randint(1, n - 5)
        v = u + rnd.randint(2, 5)
        edges.add((u, v))
    edges = list(edges)
    rnd.shuffle(edges)
    return [f"{n} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges)]


def _dag_big():
    rnd = random.Random(1908)
    n, m = 20_000, 20_000
    perm = list(range(1, n + 1))
    rnd.shuffle(perm)  # perm gives a hidden topological order
    t = [rnd.randint(1, 999) for _ in range(n)]
    edges = [(perm[i], perm[i + 1]) for i in range(0, n - 1, 2)]
    while len(edges) < m:
        i, j = sorted(rnd.sample(range(n), 2))
        edges.append((perm[i], perm[j]))
    return [f"{n} {m}\n{' '.join(map(str, t))}\n" + "\n".join(f"{u} {v}" for u, v in edges)]


def _prim_big():
    rnd = random.Random(1909)
    n = 2000
    pts = [(rnd.randint(0, 10**6), rnd.randint(0, 10**6)) for _ in range(n)]
    return [f"{n}\n" + "\n".join(f"{x} {y}" for x, y in pts)]


def _match_big():
    rnd = random.Random(1910)
    L = R = 300
    pairs = set()
    while len(pairs) < 6000:
        a = rnd.randint(1, L)
        # interns mostly fit projects near their own number, so many augmenting paths are long
        b = min(R, max(1, a + rnd.randint(-3, 3))) if rnd.random() < 0.8 else rnd.randint(1, R)
        pairs.add((a, b))
    pairs = list(pairs)
    rnd.shuffle(pairs)
    return [f"{L} {R} {len(pairs)}\n" + "\n".join(f"{a} {b}" for a, b in pairs)]


PROBLEMS = [
    # ------------------------------------------------------------------ LCA / binary lifting
    problem(
        id="cp-lca-family-tree-distance",
        title="How far apart in the family tree",
        difficulty="hard",
        track="cp",
        patterns=["trees", "binary-lifting", "lca"],
        related=["cp-gr-trees"],
        statement="""
            A family history society keeps a family tree of `n` people, numbered 1 to `n`. Person 1 is the eldest
            ancestor (the root), and every other person `v` has exactly one recorded parent `p_v`.

            For `q` pairs of people `u, v`, print the number of parent–child links on the path between them in the
            tree (go up from `u` to their closest common ancestor, then down to `v`).
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `n - 1` integers `p_2, p_3, …, p_n` (the parent
            of persons 2 to `n`; it may be empty when `n = 1`). Each of the next `q` lines has `u` and `v`.
        """,
        output_format="For each pair, print the distance on its own line.",
        constraints=[
            "1 ≤ n ≤ 2.5·10^4, 1 ≤ q ≤ 10^4",
            "the parents form a tree rooted at 1 (a parent's number can be bigger than the child's)",
            "1 ≤ u, v ≤ n (u may equal v)",
        ],
        hints=[
            "The distance is `depth[u] + depth[v] - 2·depth[lca(u, v)]`, so everything comes down to finding the lowest common ancestor fast.",
            "Walking up one parent at a time is O(depth) per pair, and a family tree can be a long chain. Store, for every person, their 2^j-th ancestor for every j.",
            "Binary lifting: first lift the deeper person by the depth difference using its binary digits; if they meet, done. Otherwise, for j from high to low, jump both whenever their 2^j-th ancestors differ. Their parent is then the LCA.",
        ],
        approach="""
            First compute everyone's **depth** with a BFS from the root (parents can have bigger numbers than
            children, so don't assume an order; build the children lists and walk from person 1).

            **Binary lifting.** Let `up[0][v]` be the parent (the root's parent is itself) and
            `up[j][v] = up[j-1][ up[j-1][v] ]`, the 2^j-th ancestor. With `LOG ≈ log2 n` levels this table takes
            O(n log n) to build.

            To find `lca(u, v)`: make `u` the deeper one and lift it by `d = depth[u] - depth[v]`, taking jump `j`
            for every set bit of `d`. If now `u = v`, that's the answer. Otherwise, for `j` from `LOG - 1` down to
            0, if `up[j][u] ≠ up[j][v]`, jump both. This keeps them **just below** the common ancestor, because a
            jump is only taken when it doesn't reach a shared ancestor; at the end the LCA is `up[0][u]`.

            Each query is O(log n), against O(n) for walking one step at a time on a long chain.

            The distance is `depth[u] + depth[v] - 2·depth[lca]`.

            Traps: the root must point to itself so jumps past the top stay at the root; and don't recurse to get
            depths in Python on a 25,000-long chain, use a BFS.
        """,
        complexity="O((n + q) log n) time, O(n log n) space",
        starter={
            "python": """
                import sys


                def solve(n: int, parent: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    # parent[v] is v's parent for v = 2..n (parent[0] and parent[1] are 0).
                    # Return the tree distance for every (u, v) in queries.
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    parent = [0, 0] + [int(x) for x in data[2 : 2 + n - 1]]
                    nums = data[2 + n - 1 :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(n, parent, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // parent[v] is v's parent for v = 2..n (parent[0] and parent[1] are 0).
                // Return the tree distance for every (u, v) in queries.
                vector<int> solve(int n, const vector<int>& parent, const vector<pair<int, int>>& queries) {
                    return vector<int>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<pair<int, int>> queries(q);
                    for (auto& [u, v] : queries) cin >> u >> v;
                    string out;
                    for (int d : solve(n, parent, queries)) out += to_string(d) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // parent[v] is v's parent for v = 2..n (parent[0] and parent[1] are 0).
                    // Return the tree distance for every query {u, v}.
                    static int[] solve(int n, int[] parent, int[][] queries) {
                        return new int[queries.length];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int d : solve(n, parent, queries)) sb.append(d).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, parent: list[int], queries: list[tuple[int, int]]) -> list[int]:
                    children: list[list[int]] = [[] for _ in range(n + 1)]
                    for v in range(2, n + 1):
                        children[parent[v]].append(v)
                    depth = [0] * (n + 1)
                    order = [1]
                    for v in order:  # BFS: order grows while we walk it
                        for c in children[v]:
                            depth[c] = depth[v] + 1
                            order.append(c)
                    LOG = max(1, n.bit_length())
                    first = parent[:]
                    first[1] = 1  # the root is its own parent
                    up = [first]
                    for _ in range(1, LOG):
                        prev = up[-1]
                        up.append([prev[prev[v]] for v in range(n + 1)])

                    def lca(u: int, v: int) -> int:
                        if depth[u] < depth[v]:
                            u, v = v, u
                        d, j = depth[u] - depth[v], 0
                        while d:
                            if d & 1:
                                u = up[j][u]
                            d >>= 1
                            j += 1
                        if u == v:
                            return u
                        for j in range(LOG - 1, -1, -1):
                            if up[j][u] != up[j][v]:
                                u, v = up[j][u], up[j][v]
                        return up[0][u]

                    return [depth[u] + depth[v] - 2 * depth[lca(u, v)] for u, v in queries]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    parent = [0, 0] + [int(x) for x in data[2 : 2 + n - 1]]
                    nums = data[2 + n - 1 :]
                    queries = [(int(nums[2 * i]), int(nums[2 * i + 1])) for i in range(q)]
                    print("\\n".join(map(str, solve(n, parent, queries))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<int> solve(int n, const vector<int>& parent, const vector<pair<int, int>>& queries) {
                    vector<vector<int>> children(n + 1);
                    for (int v = 2; v <= n; v++) children[parent[v]].push_back(v);
                    vector<int> depth(n + 1, 0), order = {1};
                    for (int i = 0; i < (int)order.size(); i++)
                        for (int c : children[order[i]]) {
                            depth[c] = depth[order[i]] + 1;
                            order.push_back(c);
                        }
                    int LOG = max(1, __lg(n) + 1);
                    vector<vector<int>> up(LOG, vector<int>(n + 1));
                    up[0] = parent;
                    up[0][1] = 1;
                    for (int j = 1; j < LOG; j++)
                        for (int v = 0; v <= n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
                    auto lca = [&](int u, int v) {
                        if (depth[u] < depth[v]) swap(u, v);
                        for (int d = depth[u] - depth[v], j = 0; d; d >>= 1, j++)
                            if (d & 1) u = up[j][u];
                        if (u == v) return u;
                        for (int j = LOG - 1; j >= 0; j--)
                            if (up[j][u] != up[j][v]) u = up[j][u], v = up[j][v];
                        return up[0][u];
                    };
                    vector<int> out;
                    for (auto [u, v] : queries) out.push_back(depth[u] + depth[v] - 2 * depth[lca(u, v)]);
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<pair<int, int>> queries(q);
                    for (auto& [u, v] : queries) cin >> u >> v;
                    string out;
                    for (int d : solve(n, parent, queries)) out += to_string(d) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] solve(int n, int[] parent, int[][] queries) {
                        int[] childCount = new int[n + 2];
                        for (int v = 2; v <= n; v++) childCount[parent[v]]++;
                        int[] start = new int[n + 2];
                        for (int v = 1; v <= n; v++) start[v + 1] = start[v] + childCount[v];
                        int[] kids = new int[Math.max(1, n - 1)], fill = start.clone();
                        for (int v = 2; v <= n; v++) kids[fill[parent[v]]++] = v;
                        int[] depth = new int[n + 1], order = new int[n];
                        int head = 0, tail = 0;
                        order[tail++] = 1;
                        while (head < tail) {
                            int v = order[head++];
                            for (int k = start[v]; k < start[v + 1]; k++) {
                                depth[kids[k]] = depth[v] + 1;
                                order[tail++] = kids[k];
                            }
                        }
                        int LOG = Math.max(1, 32 - Integer.numberOfLeadingZeros(n));
                        int[][] up = new int[LOG][];
                        up[0] = parent.clone();
                        up[0][1] = 1;
                        for (int j = 1; j < LOG; j++) {
                            up[j] = new int[n + 1];
                            for (int v = 0; v <= n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
                        }
                        int[] out = new int[queries.length];
                        for (int i = 0; i < queries.length; i++) {
                            int u = queries[i][0], v = queries[i][1];
                            int du = depth[u], dv = depth[v];
                            if (du < dv) {
                                int t = u;
                                u = v;
                                v = t;
                            }
                            for (int d = Math.abs(du - dv), j = 0; d > 0; d >>= 1, j++)
                                if ((d & 1) == 1) u = up[j][u];
                            if (u != v) {
                                for (int j = LOG - 1; j >= 0; j--)
                                    if (up[j][u] != up[j][v]) {
                                        u = up[j][u];
                                        v = up[j][v];
                                    }
                                u = up[0][u];
                            }
                            out[i] = du + dv - 2 * depth[u];
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        int[][] queries = new int[q][2];
                        for (int i = 0; i < q; i++) {
                            queries[i][0] = ni();
                            queries[i][1] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (int d : solve(n, parent, queries)) sb.append(d).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "7 4\n1 1 2 2 3 3\n4 5\n4 6\n7 7\n1 7",
            "6 3\n5 1 2 1 4\n6 3\n6 5\n4 2",
            "1 1\n\n1 1",
            "5 2\n1 2 3 4\n1 5\n2 4",
            "6 2\n1 1 1 1 1\n2 6\n1 3",
            "8 3\n1 2 3 1 5 6 7\n4 8\n3 7\n8 5",
            "9 4\n9 9 9 9 1 2 2 1\n7 8\n7 9\n6 1\n8 4",
            "4 3\n4 4 1\n2 3\n2 2\n1 3",
        ],
        big=_lca_big,
    ),
    # ------------------------------------------------------------------ Euler tour + BIT
    problem(
        id="cp-euler-tour-team-payroll",
        title="Payroll of a whole team",
        difficulty="medium",
        track="cp",
        patterns=["trees", "euler-tour", "fenwick-tree"],
        related=["cp-gr-trees", "cp-ds-fenwick"],
        statement="""
            A company has `n` employees, numbered 1 to `n`. Employee 1 is the CEO; every other employee `v` reports
            to a manager `p_v`. An employee's **team** is the employee together with everyone who reports to them
            directly or indirectly. Employee `v` earns `s_v` rupees a month.

            Process `q` events in order:

            - `1 v x`: employee `v`'s salary becomes `x`.
            - `2 v`: print the total monthly salary of `v`'s team.
        """,
        input_format="""
            The first line has `n` and `q`. The second line has `p_2 … p_n` (empty when `n = 1`). The third line has
            `s_1 … s_n`. Each of the next `q` lines is `1 v x` or `2 v`.
        """,
        output_format="For every event of type 2, print the team total on its own line.",
        constraints=[
            "1 ≤ n ≤ 2·10^4, 1 ≤ q ≤ 10^4",
            "the managers form a tree rooted at 1 (a manager's number can be bigger than the employee's)",
            "0 ≤ s_v, x ≤ 10^9",
            "there is at least one event of type 2",
        ],
        hints=[
            "Summing a team by walking it is O(team size) per question, and the CEO's team is everyone.",
            "Number the employees in DFS order (preorder). Where do the members of one team end up in that numbering?",
            "Each team is a contiguous block `tin[v] … tin[v] + size[v] - 1`. Put salaries in a Fenwick tree in that order: a raise is a point update by `x - old`, a team total is a range sum.",
        ],
        approach="""
            The trick is the **Euler tour** (DFS preorder numbering). Visit the tree depth-first from the CEO and give
            each employee the time `tin[v]` at which they are first reached. A DFS finishes `v`'s whole team before
            it moves on, so the team of `v` gets exactly the consecutive times `tin[v] … tin[v] + size[v] - 1`, where
            `size[v]` is the team size.

            That turns the tree into an array: put `s_v` at position `tin[v]`, and

            - a salary change is a **point update** (add `x - s_v`, then remember the new `s_v`);
            - a team total is a **range sum** over the team's block.

            A Fenwick tree does both in O(log n).

            To compute `tin` without recursion, use an explicit stack: pop `v`, give it the next time, push its
            children. To get sizes, walk the employees in **reverse** preorder and add each size into the
            manager's (children always come later than their manager in preorder).

            Traps: an update **sets** the salary, so add the difference, not `x`; totals can reach 2·10^13, use
            64-bit; and a recursive DFS on a 20,000-long reporting chain overflows Python's stack.
        """,
        complexity="O(n + q log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(n: int, parent: list[int], salary: list[int], events: list[list[int]]) -> list[int]:
                    # parent[v] for v = 2..n (parent[1] = 0); salary[v] for v = 1..n (salary[0] unused).
                    # events[k] is [1, v, x] or [2, v]. Return the type-2 team totals, in order.
                    return []


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    parent = [0, 0] + [int(x) for x in data[2 : 2 + n - 1]]
                    pos = 2 + n - 1
                    salary = [0] + [int(x) for x in data[pos : pos + n]]
                    pos += n
                    events = []
                    for _ in range(q):
                        size = 3 if data[pos] == b"1" else 2
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(map(str, solve(n, parent, salary, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // parent[v] for v = 2..n (parent[1] = 0); salary[v] for v = 1..n (salary[0] unused).
                // events[k] is {1, v, x} or {2, v, 0}. Return the type-2 team totals, in order.
                vector<long long> solve(int n, const vector<int>& parent, vector<long long> salary,
                                        const vector<array<long long, 3>>& events) {
                    return {};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<long long> salary(n + 1, 0);
                    for (int v = 1; v <= n; v++) cin >> salary[v];
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1];
                        e[2] = 0;
                        if (e[0] == 1) cin >> e[2];
                    }
                    string out;
                    for (long long v : solve(n, parent, salary, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // parent[v] for v = 2..n (parent[1] = 0); salary[v] for v = 1..n (salary[0] unused).
                    // events[k] is {1, v, x} or {2, v, 0}. Return the type-2 team totals, in order.
                    static List<Long> solve(int n, int[] parent, long[] salary, int[][] events) {
                        return new ArrayList<>();
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        long[] salary = new long[n + 1];
                        for (int v = 1; v <= n; v++) salary[v] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            if (events[i][0] == 1) events[i][2] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(n, parent, salary, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, parent: list[int], salary: list[int], events: list[list[int]]) -> list[int]:
                    children: list[list[int]] = [[] for _ in range(n + 1)]
                    for v in range(2, n + 1):
                        children[parent[v]].append(v)
                    tin = [0] * (n + 1)
                    order = []
                    stack = [1]
                    while stack:
                        v = stack.pop()
                        tin[v] = len(order) + 1  # 1-based for the Fenwick tree
                        order.append(v)
                        stack.extend(children[v])
                    size = [1] * (n + 1)
                    for v in reversed(order):
                        if v != 1:
                            size[parent[v]] += size[v]
                    tree = [0] * (n + 1)
                    for v in range(1, n + 1):
                        tree[tin[v]] += salary[v]
                    for i in range(1, n + 1):  # O(n) Fenwick build
                        j = i + (i & -i)
                        if j <= n:
                            tree[j] += tree[i]

                    def prefix(i: int) -> int:
                        s = 0
                        while i > 0:
                            s += tree[i]
                            i -= i & -i
                        return s

                    out = []
                    for e in events:
                        v = e[1]
                        if e[0] == 1:
                            d = e[2] - salary[v]
                            salary[v] = e[2]
                            i = tin[v]
                            while i <= n:
                                tree[i] += d
                                i += i & -i
                        else:
                            out.append(prefix(tin[v] + size[v] - 1) - prefix(tin[v] - 1))
                    return out


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, q = int(data[0]), int(data[1])
                    parent = [0, 0] + [int(x) for x in data[2 : 2 + n - 1]]
                    pos = 2 + n - 1
                    salary = [0] + [int(x) for x in data[pos : pos + n]]
                    pos += n
                    events = []
                    for _ in range(q):
                        size = 3 if data[pos] == b"1" else 2
                        events.append([int(x) for x in data[pos : pos + size]])
                        pos += size
                    print("\\n".join(map(str, solve(n, parent, salary, events))))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<long long> solve(int n, const vector<int>& parent, vector<long long> salary,
                                        const vector<array<long long, 3>>& events) {
                    vector<vector<int>> children(n + 1);
                    for (int v = 2; v <= n; v++) children[parent[v]].push_back(v);
                    vector<int> tin(n + 1), order, stack = {1};
                    while (!stack.empty()) {
                        int v = stack.back();
                        stack.pop_back();
                        order.push_back(v);
                        tin[v] = order.size();
                        for (int c : children[v]) stack.push_back(c);
                    }
                    vector<int> sz(n + 1, 1);
                    for (int i = n - 1; i > 0; i--) sz[parent[order[i]]] += sz[order[i]];
                    vector<long long> tree(n + 1, 0);
                    auto add = [&](int i, long long d) { for (; i <= n; i += i & -i) tree[i] += d; };
                    auto prefix = [&](int i) { long long s = 0; for (; i > 0; i -= i & -i) s += tree[i]; return s; };
                    for (int v = 1; v <= n; v++) add(tin[v], salary[v]);
                    vector<long long> out;
                    for (auto& e : events) {
                        int v = e[1];
                        if (e[0] == 1) {
                            add(tin[v], e[2] - salary[v]);
                            salary[v] = e[2];
                        } else {
                            out.push_back(prefix(tin[v] + sz[v] - 1) - prefix(tin[v] - 1));
                        }
                    }
                    return out;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, q;
                    cin >> n >> q;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<long long> salary(n + 1, 0);
                    for (int v = 1; v <= n; v++) cin >> salary[v];
                    vector<array<long long, 3>> events(q);
                    for (auto& e : events) {
                        cin >> e[0] >> e[1];
                        e[2] = 0;
                        if (e[0] == 1) cin >> e[2];
                    }
                    string out;
                    for (long long v : solve(n, parent, salary, events)) out += to_string(v) + '\\n';
                    cout << out;
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int n;
                    static long[] tree;

                    static void add(int i, long d) {
                        for (; i <= n; i += i & -i) tree[i] += d;
                    }

                    static long prefix(int i) {
                        long s = 0;
                        for (; i > 0; i -= i & -i) s += tree[i];
                        return s;
                    }

                    static List<Long> solve(int nn, int[] parent, long[] salary, int[][] events) {
                        n = nn;
                        List<List<Integer>> children = new ArrayList<>();
                        for (int v = 0; v <= n; v++) children.add(new ArrayList<>());
                        for (int v = 2; v <= n; v++) children.get(parent[v]).add(v);
                        int[] tin = new int[n + 1], order = new int[n], stack = new int[n];
                        int top = 0, time = 0;
                        stack[top++] = 1;
                        while (top > 0) {
                            int v = stack[--top];
                            order[time++] = v;
                            tin[v] = time;
                            for (int c : children.get(v)) stack[top++] = c;
                        }
                        int[] size = new int[n + 1];
                        Arrays.fill(size, 1);
                        for (int i = n - 1; i > 0; i--) size[parent[order[i]]] += size[order[i]];
                        tree = new long[n + 1];
                        for (int v = 1; v <= n; v++) add(tin[v], salary[v]);
                        List<Long> out = new ArrayList<>();
                        for (int[] e : events) {
                            int v = e[1];
                            if (e[0] == 1) {
                                add(tin[v], e[2] - salary[v]);
                                salary[v] = e[2];
                            } else {
                                out.add(prefix(tin[v] + size[v] - 1) - prefix(tin[v] - 1));
                            }
                        }
                        return out;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), q = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        long[] salary = new long[n + 1];
                        for (int v = 1; v <= n; v++) salary[v] = ni();
                        int[][] events = new int[q][3];
                        for (int i = 0; i < q; i++) {
                            events[i][0] = ni();
                            events[i][1] = ni();
                            if (events[i][0] == 1) events[i][2] = ni();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : solve(n, parent, salary, events)) sb.append(v).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "6 5\n1 1 2 2 3\n50 20 30 10 5 7\n2 1\n2 2\n1 4 100\n2 2\n2 6",
            "4 4\n3 1 2\n10 20 30 40\n2 3\n2 2\n1 1 0\n2 1",
            "1 3\n\n1000000000\n2 1\n1 1 0\n2 1",
            "5 3\n1 2 3 4\n1 1 1 1 1\n2 1\n2 3\n2 5",
            "5 4\n1 1 1 1\n0 0 0 0 0\n1 3 7\n1 3 2\n2 1\n2 3",
            "3 4\n1 1\n1000000000 1000000000 1000000000\n2 1\n1 2 1000000000\n2 1\n2 3",
            "7 5\n7 7 1 1 4 4\n1 2 3 4 5 6 7\n2 4\n2 7\n2 1\n1 7 0\n2 4",
            "6 3\n3 4 5 6 1\n1 1 1 1 1 1\n2 6\n2 3\n2 2",
        ],
        big=_subtree_big,
    ),
    # ------------------------------------------------------------------ tree diameter
    problem(
        id="cp-tree-diameter-village-roads",
        title="Longest drive between two villages",
        difficulty="easy",
        track="cp",
        patterns=["trees", "dfs", "bfs"],
        related=["cp-gr-trees", "cp-dp-tree"],
        statement="""
            A district has `n` villages joined by `n - 1` roads so that there is exactly one route between any two
            villages (the road map is a tree). Each road has a length in kilometres.

            The district wants to know the length of the **longest** route between any two villages, so it can
            plan how far an ambulance may have to drive.
        """,
        input_format="The first line has `n`. Each of the next `n - 1` lines has `u v w`: a road of length `w` between villages `u` and `v`.",
        output_format="Print the length of the longest route.",
        constraints=["1 ≤ n ≤ 2·10^4", "1 ≤ w ≤ 10^9", "the roads form a tree"],
        hints=[
            "Running a search from every village is O(n²). One or two searches are enough.",
            "Start anywhere and find the village farthest away from it. Claim: that village is one end of a longest route.",
            "Search again from that far village; the largest distance found is the answer. With weights, a plain DFS/BFS still gives exact distances in a tree, because each village is reached by its only route.",
        ],
        approach="""
            The classic **two-search** method:

            1. From any village (say 1) compute the distance to every village and take the farthest one, `a`.
            2. From `a` compute distances again; the largest one is the **diameter**.

            Why does step 1 land on an end of a longest route? Suppose the longest route is `x … y` and `a` is
            farthest from the start `s`. If `a` were not an end of some longest route, you could show (by looking
            at where the route `s → a` leaves the route `x … y`) that going from that point to `a` is at least as
            long as going to `x` or `y`, so swapping that end for `a` gives a route at least as long. So a longest
            route starting at `a` exists, and step 2 finds it.

            In a tree every village is reached by its single route, so any traversal (iterative DFS or BFS) that
            adds road lengths gives exact distances: no Dijkstra needed. Two traversals: **O(n)**.

            An equally good alternative is tree DP: for every village keep the two longest downward branches; the
            answer is the best sum of two.

            Traps: lengths add up to about 2·10^13, so use 64-bit; and `n = 1` has no roads, so the answer is 0.
        """,
        complexity="O(n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(n: int, roads: list[tuple[int, int, int]]) -> int:
                    # Return the length of the longest route between two villages.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + 3 * (n - 1)]))
                    roads = [(nums[3 * i], nums[3 * i + 1], nums[3 * i + 2]) for i in range(n - 1)]
                    print(solve(n, roads))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the length of the longest route between two villages.
                long long solve(int n, const vector<array<int, 3>>& roads) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<array<int, 3>> roads(n - 1);
                    for (auto& r : roads) cin >> r[0] >> r[1] >> r[2];
                    cout << solve(n, roads) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the length of the longest route between two villages.
                    static long solve(int n, int[][] roads) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[][] roads = new int[n - 1][3];
                        for (int i = 0; i < n - 1; i++) for (int j = 0; j < 3; j++) roads[i][j] = ni();
                        System.out.println(solve(n, roads));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, roads: list[tuple[int, int, int]]) -> int:
                    adj: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
                    for u, v, w in roads:
                        adj[u].append((v, w))
                        adj[v].append((u, w))

                    def farthest(src: int) -> tuple[int, int]:
                        dist = [-1] * (n + 1)
                        dist[src] = 0
                        stack = [src]
                        while stack:
                            u = stack.pop()
                            for v, w in adj[u]:
                                if dist[v] < 0:
                                    dist[v] = dist[u] + w
                                    stack.append(v)
                        best = max(range(1, n + 1), key=dist.__getitem__)
                        return best, dist[best]

                    a, _ = farthest(1)
                    return farthest(a)[1]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + 3 * (n - 1)]))
                    roads = [(nums[3 * i], nums[3 * i + 1], nums[3 * i + 2]) for i in range(n - 1)]
                    print(solve(n, roads))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                long long solve(int n, const vector<array<int, 3>>& roads) {
                    vector<vector<pair<int, int>>> adj(n + 1);
                    for (auto& r : roads) {
                        adj[r[0]].push_back({r[1], r[2]});
                        adj[r[1]].push_back({r[0], r[2]});
                    }
                    auto farthest = [&](int src) {
                        vector<long long> dist(n + 1, -1);
                        dist[src] = 0;
                        vector<int> stack = {src};
                        while (!stack.empty()) {
                            int u = stack.back();
                            stack.pop_back();
                            for (auto [v, w] : adj[u])
                                if (dist[v] < 0) {
                                    dist[v] = dist[u] + w;
                                    stack.push_back(v);
                                }
                        }
                        int best = max_element(dist.begin() + 1, dist.end()) - dist.begin();
                        return pair<int, long long>{best, dist[best]};
                    };
                    return farthest(farthest(1).first).second;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<array<int, 3>> roads(n - 1);
                    for (auto& r : roads) cin >> r[0] >> r[1] >> r[2];
                    cout << solve(n, roads) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int n;
                    static int[] head, nxt, to, wt;

                    static long[] distances(int src) {
                        long[] dist = new long[n + 1];
                        Arrays.fill(dist, -1);
                        dist[src] = 0;
                        int[] stack = new int[n];
                        int top = 0;
                        stack[top++] = src;
                        while (top > 0) {
                            int u = stack[--top];
                            for (int e = head[u]; e != -1; e = nxt[e])
                                if (dist[to[e]] < 0) {
                                    dist[to[e]] = dist[u] + wt[e];
                                    stack[top++] = to[e];
                                }
                        }
                        return dist;
                    }

                    static int argmax(long[] d) {
                        int best = 1;
                        for (int v = 2; v <= n; v++) if (d[v] > d[best]) best = v;
                        return best;
                    }

                    static long solve(int nn, int[][] roads) {
                        n = nn;
                        head = new int[n + 1];
                        Arrays.fill(head, -1);
                        int m = 2 * roads.length, k = 0;
                        nxt = new int[m];
                        to = new int[m];
                        wt = new int[m];
                        for (int[] r : roads) {
                            for (int s = 0; s < 2; s++) {
                                int u = r[s], v = r[1 - s];
                                to[k] = v;
                                wt[k] = r[2];
                                nxt[k] = head[u];
                                head[u] = k++;
                            }
                        }
                        int a = argmax(distances(1));
                        long[] d = distances(a);
                        return d[argmax(d)];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[][] roads = new int[n - 1][3];
                        for (int i = 0; i < n - 1; i++) for (int j = 0; j < 3; j++) roads[i][j] = ni();
                        System.out.println(solve(n, roads));
                    }
                }
            """,
        },
        tests=[
            "5\n1 2 3\n2 3 4\n2 4 2\n4 5 6",
            "4\n1 2 10\n1 3 1\n1 4 1",
            "1",
            "2\n2 1 1000000000",
            "6\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n5 6 1",
            "7\n4 1 5\n4 2 5\n4 3 5\n4 5 1\n5 6 1\n6 7 9",
            "5\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n4 5 1000000000",
            "8\n1 2 2\n1 3 2\n2 4 7\n2 5 1\n3 6 3\n6 7 3\n6 8 4",
        ],
        big=_diameter_big,
    ),
    # ------------------------------------------------------------------ count shortest paths
    problem(
        id="cp-count-shortest-bus-routes",
        title="Number of fastest bus routes",
        difficulty="medium",
        track="cp",
        patterns=["graphs", "dijkstra", "dp"],
        related=["cp-gr-shortest"],
        statement="""
            A city has `n` bus stops and `m` two-way bus links; link `i` joins stops `u_i` and `v_i` and takes `w_i`
            minutes. Two links may join the same pair of stops (different bus lines), and they count as different
            ways to travel.

            Riya lives at stop 1 and works at stop `n`. Print the shortest travel time from stop 1 to stop `n` and the
            **number of different routes** that achieve it, modulo 10^9 + 7. Two routes are different if their
            sequences of links differ.
        """,
        input_format="The first line has `n` and `m`. Each of the next `m` lines has `u v w`.",
        output_format="""
            Print the shortest time and the number of shortest routes modulo 10^9 + 7, separated by a space. If stop
            `n` can't be reached, print `-1 0`.
        """,
        constraints=["1 ≤ n ≤ 10^4, 0 ≤ m ≤ 2·10^4", "1 ≤ w ≤ 10^9", "1 ≤ u, v ≤ n, u ≠ v"],
        hints=[
            "Enumerating routes is hopeless: the count can grow exponentially. Count them while you compute distances.",
            "Run Dijkstra from stop 1. Every shortest route to `v` ends with a link `u → v` where `dist[u] + w = dist[v]`.",
            "Keep `ways[v]`. When a link gives a strictly shorter distance, reset `ways[v] = ways[u]`; when it ties, add `ways[u]`. Because weights are positive, `ways[u]` is final when `u` is taken from the heap.",
        ],
        approach="""
            Run **Dijkstra** from stop 1 and carry a second array `ways`, with `ways[1] = 1`.

            When stop `u` is popped with its final distance, relax each link `u → v` of length `w`:

            - if `dist[u] + w < dist[v]`, a strictly better route was found: set `dist[v] = dist[u] + w`,
              `ways[v] = ways[u]`, and push `v`;
            - if `dist[u] + w == dist[v]`, these are more shortest routes: `ways[v] += ways[u]` (mod p).

            Why is this right? Every shortest route to `v` has a last link `u → v` with `dist[u] + w = dist[v]`,
            and the shortest routes to `v` are the disjoint union, over such `u`, of "a shortest route to `u` plus
            this link". All weights are **positive**, so every such `u` has `dist[u] < dist[v]` and is popped (with
            its count final) before `v`. Each predecessor adds its count exactly once, when it is popped.

            Complexity is Dijkstra's **O((n + m) log n)**.

            Traps: skip stale heap entries (`d > dist[u]`), or a stop's count gets added twice; parallel links are
            separate routes, so don't merge them; distances reach 10^13 (64-bit); and with zero-weight links this
            counting breaks, which is why weights here are at least 1.
        """,
        complexity="O((n + m) log n) time, O(n + m) space",
        starter={
            "python": """
                import sys


                def solve(n: int, links: list[tuple[int, int, int]]) -> tuple[int, int]:
                    # Return (shortest time from 1 to n, number of shortest routes mod 1e9+7), or (-1, 0).
                    return (-1, 0)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 3 * m]))
                    links = [(nums[3 * i], nums[3 * i + 1], nums[3 * i + 2]) for i in range(m)]
                    print(*solve(n, links))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return {shortest time from 1 to n, number of shortest routes mod 1e9+7}, or {-1, 0}.
                pair<long long, long long> solve(int n, const vector<array<int, 3>>& links) {
                    return {-1, 0};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<array<int, 3>> links(m);
                    for (auto& e : links) cin >> e[0] >> e[1] >> e[2];
                    auto [d, ways] = solve(n, links);
                    cout << d << ' ' << ways << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {shortest time from 1 to n, number of shortest routes mod 1e9+7}, or {-1, 0}.
                    static long[] solve(int n, int[][] links) {
                        return new long[] {-1, 0};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] links = new int[m][3];
                        for (int i = 0; i < m; i++) for (int j = 0; j < 3; j++) links[i][j] = ni();
                        long[] ans = solve(n, links);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        solution={
            "python": """
                import heapq
                import sys

                MOD = 10**9 + 7


                def solve(n: int, links: list[tuple[int, int, int]]) -> tuple[int, int]:
                    adj: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
                    for u, v, w in links:
                        adj[u].append((v, w))
                        adj[v].append((u, w))
                    INF = float("inf")
                    dist = [INF] * (n + 1)
                    ways = [0] * (n + 1)
                    dist[1], ways[1] = 0, 1
                    heap = [(0, 1)]
                    while heap:
                        d, u = heapq.heappop(heap)
                        if d > dist[u]:
                            continue  # stale entry
                        for v, w in adj[u]:
                            nd = d + w
                            if nd < dist[v]:
                                dist[v] = nd
                                ways[v] = ways[u]
                                heapq.heappush(heap, (nd, v))
                            elif nd == dist[v]:
                                ways[v] = (ways[v] + ways[u]) % MOD
                    if dist[n] == INF:
                        return (-1, 0)
                    return (dist[n], ways[n] % MOD)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 3 * m]))
                    links = [(nums[3 * i], nums[3 * i + 1], nums[3 * i + 2]) for i in range(m)]
                    print(*solve(n, links))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                pair<long long, long long> solve(int n, const vector<array<int, 3>>& links) {
                    const long long MOD = 1000000007, INF = LLONG_MAX;
                    vector<vector<pair<int, int>>> adj(n + 1);
                    for (auto& e : links) {
                        adj[e[0]].push_back({e[1], e[2]});
                        adj[e[1]].push_back({e[0], e[2]});
                    }
                    vector<long long> dist(n + 1, INF), ways(n + 1, 0);
                    dist[1] = 0;
                    ways[1] = 1;
                    priority_queue<pair<long long, int>, vector<pair<long long, int>>, greater<>> pq;
                    pq.push({0, 1});
                    while (!pq.empty()) {
                        auto [d, u] = pq.top();
                        pq.pop();
                        if (d > dist[u]) continue;
                        for (auto [v, w] : adj[u]) {
                            long long nd = d + w;
                            if (nd < dist[v]) {
                                dist[v] = nd;
                                ways[v] = ways[u];
                                pq.push({nd, v});
                            } else if (nd == dist[v]) {
                                ways[v] = (ways[v] + ways[u]) % MOD;
                            }
                        }
                    }
                    if (dist[n] == INF) return {-1, 0};
                    return {dist[n], ways[n] % MOD};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<array<int, 3>> links(m);
                    for (auto& e : links) cin >> e[0] >> e[1] >> e[2];
                    auto [d, ways] = solve(n, links);
                    cout << d << ' ' << ways << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long[] solve(int n, int[][] links) {
                        final long MOD = 1_000_000_007L, INF = Long.MAX_VALUE;
                        List<List<int[]>> adj = new ArrayList<>();
                        for (int i = 0; i <= n; i++) adj.add(new ArrayList<>());
                        for (int[] e : links) {
                            adj.get(e[0]).add(new int[] {e[1], e[2]});
                            adj.get(e[1]).add(new int[] {e[0], e[2]});
                        }
                        long[] dist = new long[n + 1], ways = new long[n + 1];
                        Arrays.fill(dist, INF);
                        dist[1] = 0;
                        ways[1] = 1;
                        PriorityQueue<long[]> pq = new PriorityQueue<>((x, y) -> Long.compare(x[0], y[0]));
                        pq.add(new long[] {0, 1});
                        while (!pq.isEmpty()) {
                            long[] top = pq.poll();
                            long d = top[0];
                            int u = (int) top[1];
                            if (d > dist[u]) continue;
                            for (int[] e : adj.get(u)) {
                                int v = e[0];
                                long nd = d + e[1];
                                if (nd < dist[v]) {
                                    dist[v] = nd;
                                    ways[v] = ways[u];
                                    pq.add(new long[] {nd, v});
                                } else if (nd == dist[v]) {
                                    ways[v] = (ways[v] + ways[u]) % MOD;
                                }
                            }
                        }
                        if (dist[n] == INF) return new long[] {-1, 0};
                        return new long[] {dist[n], ways[n] % MOD};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] links = new int[m][3];
                        for (int i = 0; i < m; i++) for (int j = 0; j < 3; j++) links[i][j] = ni();
                        long[] ans = solve(n, links);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        tests=[
            "4 4\n1 2 1\n2 4 1\n1 3 1\n3 4 1",
            "4 5\n1 2 2\n1 3 1\n3 2 1\n2 4 3\n3 4 4",
            "1 0",
            "3 1\n1 2 5",
            "2 3\n1 2 4\n2 1 4\n1 2 5",
            "5 6\n1 2 1000000000\n2 5 1000000000\n1 3 1000000000\n3 5 1000000000\n1 4 1\n4 5 1999999999",
            "6 7\n1 2 1\n1 3 1\n2 4 1\n3 4 1\n4 5 1\n4 6 3\n5 6 1",
            "5 4\n1 2 1\n2 3 1\n4 5 1\n3 1 7",
        ],
        big=_routes_big,
    ),
    # ------------------------------------------------------------------ 0-1 BFS
    problem(
        id="cp-zero-one-bfs-break-walls",
        title="Fewest walls to break across the old fort",
        difficulty="medium",
        track="cp",
        patterns=["bfs", "graphs", "matrix", "0-1-bfs"],
        related=["cp-gr-traversal"],
        statement="""
            A heritage team surveys an old fort laid out as a grid of `n` rows and `m` columns. Each cell is either
            open ground `.` or a crumbling wall `#`. The team starts in the top-left cell and must reach the
            bottom-right cell, moving up, down, left or right one cell at a time.

            Walking onto open ground is free; stepping onto a wall cell means breaking it, which costs 1. Print the
            fewest walls that must be broken to get from the start to the goal. The start and goal cells are always
            open ground.
        """,
        input_format="The first line has `n` and `m`. Each of the next `n` lines is a string of `m` characters, `.` or `#`.",
        output_format="Print the minimum number of walls broken.",
        constraints=["1 ≤ n, m ≤ 400", "the top-left and bottom-right cells are `.`"],
        hints=[
            "This is a shortest path where every step costs 0 or 1. Dijkstra works, but there's something simpler and faster.",
            "In plain BFS the queue holds distances `d` and `d + 1` only. A step of cost 0 keeps the same distance, so where should it go in the queue?",
            "0-1 BFS: use a deque. Push the neighbour to the **front** when the step costs 0 and to the **back** when it costs 1, updating its distance only when it improves.",
        ],
        approach="""
            Model each cell as a node; moving into a neighbour costs `1` if it is a wall and `0` otherwise. We need
            the cheapest path from the top-left to the bottom-right cell.

            **0-1 BFS** solves shortest paths when every edge costs 0 or 1. Keep a deque and `dist` (∞ at the start).
            Pop a cell from the front; for each neighbour with cost `c`, if `dist[cell] + c < dist[nb]`, update it and
            push `nb` to the **front** if `c = 0` or to the **back** if `c = 1`.

            Why it works: at any moment the deque holds cells whose distances are `d` (at the front) and `d + 1` (at
            the back), in sorted order. A 0-step keeps a distance `d` cell at the front, a 1-step puts a `d + 1`
            cell at the back, so the deque stays sorted, just like Dijkstra's heap but with O(1) operations. A cell
            can be pushed more than once; when it is popped with a stale distance its relaxations simply fail.

            Each cell is relaxed a constant number of times: **O(n·m)**, versus O(n·m log(n·m)) for Dijkstra.

            Trap: a plain BFS that counts steps (instead of walls) gives the wrong answer; and pushing 0-cost moves to
            the back breaks the ordering.
        """,
        complexity="O(n·m) time and space",
        starter={
            "python": """
                import sys


                def solve(grid: list[str]) -> int:
                    # Return the fewest '#' cells entered on a path from top-left to bottom-right.
                    return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(solve(data[2 : 2 + n]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the fewest '#' cells entered on a path from top-left to bottom-right.
                int solve(const vector<string>& grid) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<string> grid(n);
                    for (auto& row : grid) cin >> row;
                    cout << solve(grid) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the fewest '#' cells entered on a path from top-left to bottom-right.
                    static int solve(String[] grid) {
                        return 0;
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        int n = Integer.parseInt(st.nextToken());
                        String[] grid = new String[n];
                        for (int i = 0; i < n; i++) grid[i] = br.readLine().trim();
                        System.out.println(solve(grid));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys
                from collections import deque


                def solve(grid: list[str]) -> int:
                    n, m = len(grid), len(grid[0])
                    cost = [1 if ch == "#" else 0 for row in grid for ch in row]  # flattened cells
                    INF = n * m + 1
                    dist = [INF] * (n * m)
                    dist[0] = 0
                    dq = deque([0])
                    while dq:
                        cell = dq.popleft()
                        d = dist[cell]
                        r, c = divmod(cell, m)
                        for nb, ok in ((cell - m, r > 0), (cell + m, r < n - 1), (cell - 1, c > 0), (cell + 1, c < m - 1)):
                            if ok:
                                nd = d + cost[nb]
                                if nd < dist[nb]:
                                    dist[nb] = nd
                                    if cost[nb]:
                                        dq.append(nb)
                                    else:
                                        dq.appendleft(nb)
                    return dist[n * m - 1]


                def main() -> None:
                    data = sys.stdin.read().split()
                    n = int(data[0])
                    print(solve(data[2 : 2 + n]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                int solve(const vector<string>& grid) {
                    int n = grid.size(), m = grid[0].size();
                    vector<int> dist(n * m, INT_MAX);
                    deque<int> dq = {0};
                    dist[0] = 0;
                    const int dr[] = {-1, 1, 0, 0}, dc[] = {0, 0, -1, 1};
                    while (!dq.empty()) {
                        int cell = dq.front();
                        dq.pop_front();
                        int r = cell / m, c = cell % m;
                        for (int k = 0; k < 4; k++) {
                            int nr = r + dr[k], nc = c + dc[k];
                            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                            int w = grid[nr][nc] == '#', nb = nr * m + nc;
                            if (dist[cell] + w < dist[nb]) {
                                dist[nb] = dist[cell] + w;
                                if (w) dq.push_back(nb);
                                else dq.push_front(nb);
                            }
                        }
                    }
                    return dist[n * m - 1];
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<string> grid(n);
                    for (auto& row : grid) cin >> row;
                    cout << solve(grid) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int solve(String[] grid) {
                        int n = grid.length, m = grid[0].length();
                        int[] dist = new int[n * m];
                        Arrays.fill(dist, Integer.MAX_VALUE);
                        dist[0] = 0;
                        ArrayDeque<Integer> dq = new ArrayDeque<>();
                        dq.add(0);
                        int[] dr = {-1, 1, 0, 0}, dc = {0, 0, -1, 1};
                        while (!dq.isEmpty()) {
                            int cell = dq.pollFirst();
                            int r = cell / m, c = cell % m;
                            for (int k = 0; k < 4; k++) {
                                int nr = r + dr[k], nc = c + dc[k];
                                if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                                int w = grid[nr].charAt(nc) == '#' ? 1 : 0, nb = nr * m + nc;
                                if (dist[cell] + w < dist[nb]) {
                                    dist[nb] = dist[cell] + w;
                                    if (w == 1) dq.addLast(nb);
                                    else dq.addFirst(nb);
                                }
                            }
                        }
                        return dist[n * m - 1];
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        StringTokenizer st = new StringTokenizer(br.readLine());
                        int n = Integer.parseInt(st.nextToken());
                        String[] grid = new String[n];
                        for (int i = 0; i < n; i++) grid[i] = br.readLine().trim();
                        System.out.println(solve(grid));
                    }
                }
            """,
        },
        tests=[
            "3 3\n.#.\n###\n.#.",
            "5 5\n.#...\n.#.#.\n.#.#.\n.#.#.\n...#.",
            "1 1\n.",
            "2 2\n..\n..",
            "3 5\n.....\n#####\n.....",
            "4 4\n.###\n####\n####\n###.",
            "2 3\n.#.\n##.",
            "1 5\n.###.",
            "4 6\n..####\n#.#..#\n#...#.\n####..",
        ],
        big=_walls_big,
    ),
    # ------------------------------------------------------------------ SCC
    problem(
        id="cp-scc-one-way-lanes",
        title="Neighbourhoods on one-way lanes",
        difficulty="medium",
        track="cp",
        patterns=["graphs", "dfs", "scc"],
        related=["cp-gr-scc"],
        statement="""
            An old town has `n` junctions and `m` one-way lanes; lane `i` goes from junction `u_i` to junction `v_i`.
            The town council calls a group of junctions a **neighbourhood** if, inside the town, you can drive from
            any junction of the group to any other one and back, and the group can't be made bigger without
            breaking that.

            Every junction belongs to exactly one neighbourhood. Print how many neighbourhoods there are and how many
            junctions the largest one has.
        """,
        input_format="The first line has `n` and `m`. Each of the next `m` lines has `u v`: a one-way lane from `u` to `v`.",
        output_format="Print the number of neighbourhoods and the size of the largest one, separated by a space.",
        constraints=["1 ≤ n ≤ 2·10^4, 0 ≤ m ≤ 2.5·10^4", "1 ≤ u, v ≤ n (a lane may loop back to the same junction, and lanes may repeat)"],
        hints=[
            "Neighbourhoods are the strongly connected components of the directed graph. Checking reachability for every pair is far too slow.",
            "Tarjan's algorithm finds them in one DFS: keep the DFS order `idx[v]` and `low[v]`, the smallest order reachable from v's subtree using at most one back edge to a vertex still on the stack.",
            "When `low[v] == idx[v]` after finishing `v`, pop the stack down to `v`: that's one component. In Python, write the DFS with an explicit stack; a chain of 20,000 lanes breaks recursion.",
        ],
        approach="""
            The neighbourhoods are the **strongly connected components (SCCs)**.

            **Tarjan's algorithm** does one DFS. Each vertex gets a discovery number `idx[v]` and is pushed on an
            auxiliary stack. `low[v]` is the smallest discovery number reachable from `v`'s DFS subtree by tree edges
            plus one edge to a vertex that is still on the stack. While exploring `v → w`:

            - if `w` is new, recurse, then `low[v] = min(low[v], low[w])`;
            - if `w` is on the stack, `low[v] = min(low[v], idx[w])`;
            - if `w` is finished and off the stack, it belongs to an earlier component: ignore it.

            When `v` finishes with `low[v] == idx[v]`, nothing in its subtree reaches above `v`, so `v` is the root
            of a component: pop the stack down to `v` and count the popped vertices.

            **Kosaraju** is the other classic: DFS for finish order, then DFS on the reversed graph in reverse finish
            order; each second-pass tree is one SCC.

            Both run in **O(n + m)**.

            Traps: the graph can be one long cycle, so a recursive DFS overflows in Python (and can in Java); use an
            explicit stack with a per-vertex edge pointer. Self-loops and repeated lanes change nothing.
        """,
        complexity="O(n + m) time and space",
        starter={
            "python": """
                import sys


                def solve(n: int, lanes: list[tuple[int, int]]) -> tuple[int, int]:
                    # Return (number of strongly connected components, size of the largest one).
                    return (0, 0)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * m]))
                    lanes = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(*solve(n, lanes))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return {number of strongly connected components, size of the largest one}.
                pair<int, int> solve(int n, const vector<pair<int, int>>& lanes) {
                    return {0, 0};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<pair<int, int>> lanes(m);
                    for (auto& [u, v] : lanes) cin >> u >> v;
                    auto [count, largest] = solve(n, lanes);
                    cout << count << ' ' << largest << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {number of strongly connected components, size of the largest one}.
                    static int[] solve(int n, int[][] lanes) {
                        return new int[] {0, 0};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] lanes = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            lanes[i][0] = ni();
                            lanes[i][1] = ni();
                        }
                        int[] ans = solve(n, lanes);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, lanes: list[tuple[int, int]]) -> tuple[int, int]:
                    adj: list[list[int]] = [[] for _ in range(n + 1)]
                    for u, v in lanes:
                        adj[u].append(v)
                    idx = [0] * (n + 1)  # 0 = not visited yet
                    low = [0] * (n + 1)
                    on_stack = [False] * (n + 1)
                    ptr = [0] * (n + 1)
                    stack: list[int] = []
                    counter = 1
                    count = largest = 0
                    for s in range(1, n + 1):
                        if idx[s]:
                            continue
                        idx[s] = low[s] = counter
                        counter += 1
                        stack.append(s)
                        on_stack[s] = True
                        work = [s]
                        while work:
                            v = work[-1]
                            if ptr[v] < len(adj[v]):
                                w = adj[v][ptr[v]]
                                ptr[v] += 1
                                if not idx[w]:
                                    idx[w] = low[w] = counter
                                    counter += 1
                                    stack.append(w)
                                    on_stack[w] = True
                                    work.append(w)
                                elif on_stack[w] and idx[w] < low[v]:
                                    low[v] = idx[w]
                                continue
                            work.pop()
                            if work and low[v] < low[work[-1]]:
                                low[work[-1]] = low[v]
                            if low[v] == idx[v]:
                                size = 0
                                while True:
                                    x = stack.pop()
                                    on_stack[x] = False
                                    size += 1
                                    if x == v:
                                        break
                                count += 1
                                largest = max(largest, size)
                    return (count, largest)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * m]))
                    lanes = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(*solve(n, lanes))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Kosaraju: finish order on the graph, then components on the reversed graph.
                pair<int, int> solve(int n, const vector<pair<int, int>>& lanes) {
                    vector<vector<int>> adj(n + 1), radj(n + 1);
                    for (auto [u, v] : lanes) {
                        adj[u].push_back(v);
                        radj[v].push_back(u);
                    }
                    vector<int> order, ptr(n + 1, 0);
                    vector<char> seen(n + 1, 0);
                    for (int s = 1; s <= n; s++) {
                        if (seen[s]) continue;
                        vector<int> work = {s};
                        seen[s] = 1;
                        while (!work.empty()) {
                            int v = work.back();
                            if (ptr[v] < (int)adj[v].size()) {
                                int w = adj[v][ptr[v]++];
                                if (!seen[w]) {
                                    seen[w] = 1;
                                    work.push_back(w);
                                }
                            } else {
                                order.push_back(v);
                                work.pop_back();
                            }
                        }
                    }
                    vector<int> comp(n + 1, -1);
                    int count = 0, largest = 0;
                    for (int i = n - 1; i >= 0; i--) {
                        int s = order[i];
                        if (comp[s] != -1) continue;
                        int size = 0;
                        vector<int> work = {s};
                        comp[s] = count;
                        while (!work.empty()) {
                            int v = work.back();
                            work.pop_back();
                            size++;
                            for (int w : radj[v])
                                if (comp[w] == -1) {
                                    comp[w] = count;
                                    work.push_back(w);
                                }
                        }
                        count++;
                        largest = max(largest, size);
                    }
                    return {count, largest};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<pair<int, int>> lanes(m);
                    for (auto& [u, v] : lanes) cin >> u >> v;
                    auto [count, largest] = solve(n, lanes);
                    cout << count << ' ' << largest << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] solve(int n, int[][] lanes) {
                        int m = lanes.length;
                        int[] start = new int[n + 2], to = new int[m];
                        for (int[] e : lanes) start[e[0] + 1]++;
                        for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
                        int[] fill = start.clone();
                        for (int[] e : lanes) to[fill[e[0]]++] = e[1];
                        int[] idx = new int[n + 1], low = new int[n + 1], ptr = new int[n + 1];
                        int[] stack = new int[n], work = new int[n];
                        boolean[] onStack = new boolean[n + 1];
                        int sp = 0, counter = 1, count = 0, largest = 0;
                        for (int s = 1; s <= n; s++) {
                            if (idx[s] != 0) continue;
                            int wp = 0;
                            idx[s] = low[s] = counter++;
                            stack[sp++] = s;
                            onStack[s] = true;
                            ptr[s] = start[s];
                            work[wp++] = s;
                            while (wp > 0) {
                                int v = work[wp - 1];
                                if (ptr[v] < start[v + 1]) {
                                    int w = to[ptr[v]++];
                                    if (idx[w] == 0) {
                                        idx[w] = low[w] = counter++;
                                        stack[sp++] = w;
                                        onStack[w] = true;
                                        ptr[w] = start[w];
                                        work[wp++] = w;
                                    } else if (onStack[w]) {
                                        low[v] = Math.min(low[v], idx[w]);
                                    }
                                    continue;
                                }
                                wp--;
                                if (wp > 0) low[work[wp - 1]] = Math.min(low[work[wp - 1]], low[v]);
                                if (low[v] == idx[v]) {
                                    int size = 0, x;
                                    do {
                                        x = stack[--sp];
                                        onStack[x] = false;
                                        size++;
                                    } while (x != v);
                                    count++;
                                    largest = Math.max(largest, size);
                                }
                            }
                        }
                        return new int[] {count, largest};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] lanes = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            lanes[i][0] = ni();
                            lanes[i][1] = ni();
                        }
                        int[] ans = solve(n, lanes);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        tests=[
            "5 5\n1 2\n2 3\n3 1\n3 4\n4 5",
            "4 5\n1 2\n2 1\n3 4\n4 3\n2 3",
            "4 0",
            "1 0",
            "3 3\n1 1\n2 3\n3 2",
            "6 6\n1 2\n2 3\n3 4\n4 5\n5 6\n6 1",
            "6 5\n1 2\n2 3\n3 4\n4 5\n5 6",
            "4 6\n1 2\n2 1\n3 4\n4 3\n2 3\n4 1",
            "7 9\n1 2\n2 3\n3 1\n3 4\n4 5\n5 6\n6 4\n6 7\n7 7",
        ],
        big=_scc_big,
    ),
    # ------------------------------------------------------------------ bridges
    problem(
        id="cp-bridges-critical-fibre-links",
        title="Critical fibre links in a campus network",
        difficulty="hard",
        track="cp",
        patterns=["graphs", "dfs", "bridges"],
        related=["cp-gr-scc", "cp-gr-traversal"],
        statement="""
            A university campus has `n` buildings connected by `m` two-way fibre links. A link is **critical** if
            cutting it alone would split some pair of buildings that can currently reach each other into two parts
            that can't.

            Print how many links are critical. The network may already be in several separate pieces.
        """,
        input_format="The first line has `n` and `m`. Each of the next `m` lines has `u v`: a link between buildings `u` and `v`.",
        output_format="Print the number of critical links.",
        constraints=[
            "1 ≤ n ≤ 2·10^4, 0 ≤ m ≤ 2.5·10^4",
            "u ≠ v, and no two links join the same pair of buildings",
        ],
        hints=[
            "Removing each link and re-checking connectivity is O(m·(n + m)). One DFS can find all critical links (bridges) at once.",
            "Record the DFS entry time `tin[v]`, and `low[v]`: the smallest entry time reachable from v's DFS subtree using tree edges down plus at most one non-tree edge.",
            "A tree edge `p → v` is a bridge exactly when `low[v] > tin[p]`: nothing below `v` can climb back to `p` or above without that edge. Skip only the edge you arrived by, and use an explicit stack in Python.",
        ],
        approach="""
            Critical links are the **bridges** of the graph. Run a DFS from every unvisited building. For each
            vertex record `tin[v]`, its entry time, and

            `low[v] = min(tin[v], tin[x] for every non-tree edge v–x, low[c] for every DFS child c)`.

            `low[v]` is the earliest-entered vertex that `v`'s subtree can reach without using the tree edge into
            `v`. If `low[v] > tin[p]` for the tree edge `p–v`, the subtree of `v` has **no** other way up to `p` or
            any ancestor, so cutting `p–v` disconnects it: a bridge. If `low[v] ≤ tin[p]`, some back edge from the
            subtree reaches `p` or higher, forming a cycle through `p–v`, so it isn't a bridge.

            When scanning `v`'s neighbours, skip the **edge** you entered `v` by (track its id; that also handles
            parallel links correctly in general), and treat every other visited neighbour as a back edge.

            One DFS per piece: **O(n + m)** total.

            Traps: the network can be one long path of 20,000 buildings, so recursion overflows in Python; use an
            explicit stack with an edge pointer, and update the parent's `low` when a child finishes. Isolated
            buildings and separate pieces need their own DFS starts.
        """,
        complexity="O(n + m) time and space",
        starter={
            "python": """
                import sys


                def solve(n: int, links: list[tuple[int, int]]) -> int:
                    # Return the number of bridges (links whose removal disconnects their two ends).
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * m]))
                    links = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(solve(n, links))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the number of bridges (links whose removal disconnects their two ends).
                int solve(int n, const vector<pair<int, int>>& links) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<pair<int, int>> links(m);
                    for (auto& [u, v] : links) cin >> u >> v;
                    cout << solve(n, links) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the number of bridges (links whose removal disconnects their two ends).
                    static int solve(int n, int[][] links) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] links = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            links[i][0] = ni();
                            links[i][1] = ni();
                        }
                        System.out.println(solve(n, links));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, links: list[tuple[int, int]]) -> int:
                    adj: list[list[tuple[int, int]]] = [[] for _ in range(n + 1)]
                    for eid, (u, v) in enumerate(links):
                        adj[u].append((v, eid))
                        adj[v].append((u, eid))
                    tin = [0] * (n + 1)  # 0 = not visited
                    low = [0] * (n + 1)
                    via = [-1] * (n + 1)  # id of the tree edge used to enter each vertex
                    ptr = [0] * (n + 1)
                    timer = 1
                    bridges = 0
                    for s in range(1, n + 1):
                        if tin[s]:
                            continue
                        tin[s] = low[s] = timer
                        timer += 1
                        stack = [s]
                        while stack:
                            v = stack[-1]
                            if ptr[v] < len(adj[v]):
                                w, eid = adj[v][ptr[v]]
                                ptr[v] += 1
                                if eid == via[v]:
                                    continue
                                if tin[w]:
                                    if tin[w] < low[v]:
                                        low[v] = tin[w]
                                else:
                                    tin[w] = low[w] = timer
                                    timer += 1
                                    via[w] = eid
                                    stack.append(w)
                                continue
                            stack.pop()
                            if stack:
                                p = stack[-1]
                                if low[v] < low[p]:
                                    low[p] = low[v]
                                if low[v] > tin[p]:
                                    bridges += 1
                    return bridges


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * m]))
                    links = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(solve(n, links))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                int timer_, bridges;
                vector<int> tin, low;
                vector<vector<pair<int, int>>> adj;

                void dfs(int v, int via) {
                    tin[v] = low[v] = ++timer_;
                    for (auto [w, eid] : adj[v]) {
                        if (eid == via) continue;
                        if (tin[w]) {
                            low[v] = min(low[v], tin[w]);
                        } else {
                            dfs(w, eid);
                            low[v] = min(low[v], low[w]);
                            if (low[w] > tin[v]) bridges++;
                        }
                    }
                }

                int solve(int n, const vector<pair<int, int>>& links) {
                    adj.assign(n + 1, {});
                    for (int i = 0; i < (int)links.size(); i++) {
                        adj[links[i].first].push_back({links[i].second, i});
                        adj[links[i].second].push_back({links[i].first, i});
                    }
                    tin.assign(n + 1, 0);
                    low.assign(n + 1, 0);
                    timer_ = bridges = 0;
                    for (int s = 1; s <= n; s++)
                        if (!tin[s]) dfs(s, -1);
                    return bridges;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<pair<int, int>> links(m);
                    for (auto& [u, v] : links) cin >> u >> v;
                    cout << solve(n, links) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int solve(int n, int[][] links) {
                        int m = links.length;
                        int[] head = new int[n + 1], nxt = new int[2 * m], to = new int[2 * m];
                        Arrays.fill(head, -1);
                        for (int i = 0; i < m; i++) {
                            // half-edges 2i and 2i+1 belong to link i
                            to[2 * i] = links[i][1];
                            nxt[2 * i] = head[links[i][0]];
                            head[links[i][0]] = 2 * i;
                            to[2 * i + 1] = links[i][0];
                            nxt[2 * i + 1] = head[links[i][1]];
                            head[links[i][1]] = 2 * i + 1;
                        }
                        int[] tin = new int[n + 1], low = new int[n + 1], via = new int[n + 1], ptr = new int[n + 1];
                        int[] stack = new int[n];
                        int timer = 1, bridges = 0;
                        for (int s = 1; s <= n; s++) {
                            if (tin[s] != 0) continue;
                            int sp = 0;
                            tin[s] = low[s] = timer++;
                            via[s] = -1;
                            ptr[s] = head[s];
                            stack[sp++] = s;
                            while (sp > 0) {
                                int v = stack[sp - 1];
                                if (ptr[v] != -1) {
                                    int e = ptr[v];
                                    ptr[v] = nxt[e];
                                    if ((e >> 1) == via[v]) continue;
                                    int w = to[e];
                                    if (tin[w] != 0) {
                                        low[v] = Math.min(low[v], tin[w]);
                                    } else {
                                        tin[w] = low[w] = timer++;
                                        via[w] = e >> 1;
                                        ptr[w] = head[w];
                                        stack[sp++] = w;
                                    }
                                    continue;
                                }
                                sp--;
                                if (sp > 0) {
                                    int p = stack[sp - 1];
                                    low[p] = Math.min(low[p], low[v]);
                                    if (low[v] > tin[p]) bridges++;
                                }
                            }
                        }
                        return bridges;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] links = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            links[i][0] = ni();
                            links[i][1] = ni();
                        }
                        System.out.println(solve(n, links));
                    }
                }
            """,
        },
        tests=[
            "5 5\n1 2\n2 3\n3 1\n3 4\n4 5",
            "7 7\n1 2\n2 3\n3 1\n4 5\n5 6\n6 4\n3 4",
            "1 0",
            "4 4\n1 2\n2 3\n3 4\n4 1",
            "4 3\n1 2\n2 3\n3 4",
            "6 4\n1 2\n3 4\n4 5\n5 3",
            "5 6\n1 2\n2 3\n3 1\n3 4\n4 5\n5 3",
            "2 1\n2 1",
            "8 9\n1 2\n2 3\n3 4\n4 2\n4 5\n5 6\n6 7\n7 5\n7 8",
        ],
        big=_bridges_big,
    ),
    # ------------------------------------------------------------------ DAG longest path
    problem(
        id="cp-dag-longest-task-chain",
        title="Longest chain of dependent jobs",
        difficulty="easy",
        track="cp",
        patterns=["graphs", "topological-sort", "dp"],
        related=["cp-gr-dag"],
        statement="""
            A build server has `n` jobs. Job `i` takes `t_i` minutes. Some jobs depend on others: a dependency
            `u v` means job `v` can only start after job `u` has finished. There are no circular dependencies.

            A **chain** is a sequence of jobs where each one depends on the previous one. Print the largest total
            time of any chain (a single job is a chain too). This is the least time the whole build can take, even
            with unlimited machines.
        """,
        input_format="""
            The first line has `n` and `m`. The second line has `t_1 … t_n`. Each of the next `m` lines has `u v`.
        """,
        output_format="Print the largest total time of a chain.",
        constraints=["1 ≤ n ≤ 2·10^4, 0 ≤ m ≤ 2·10^4", "1 ≤ t_i ≤ 10^9", "the dependencies have no cycle; a pair may repeat"],
        hints=[
            "Trying every chain is exponential. If you knew the best chain ending at every job, the answer is the largest of those.",
            "`best[v] = t_v + max(best[u])` over the jobs `u` that `v` depends on. You need every `best[u]` before computing `best[v]`.",
            "Process jobs in topological order with Kahn's algorithm (repeatedly take a job whose dependencies are all done), pushing `best[u]` forward along each edge.",
        ],
        approach="""
            Let `best[v]` be the largest total of a chain that **ends** at job `v`. The last step of such a chain
            comes from some job `u` with an edge `u → v`, so

            `best[v] = t_v + max(0, max over edges u → v of best[u])`.

            This is a DP on a **DAG**: it is well-defined only because there are no cycles, and we must evaluate it
            in an order where every `u` comes before `v`, which is a **topological order**.

            **Kahn's algorithm** gives one: count `indeg[v]`, start a queue with all jobs of in-degree 0, and when you
            pop `u`, for each edge `u → v` do `best[v] = max(best[v], best[u] + t_v)` and decrement `indeg[v]`;
            when it hits 0, push `v`. By then every predecessor of `v` has pushed its value, so `best[v]` is final.
            Initialise `best[v] = t_v`.

            The answer is `max(best)`. Every job and edge is handled once: **O(n + m)**.

            Traps: the answer can reach 2·10^13, so use 64-bit integers; and "longest path" in a general graph is
            NP-hard, so this only works because the graph is acyclic.
        """,
        complexity="O(n + m) time and space",
        starter={
            "python": """
                import sys


                def solve(t: list[int], deps: list[tuple[int, int]]) -> int:
                    # t[i] is the time of job i + 1. Return the largest total time of a dependency chain.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    t = [int(x) for x in data[2 : 2 + n]]
                    nums = list(map(int, data[2 + n : 2 + n + 2 * m]))
                    deps = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(solve(t, deps))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // t[i] is the time of job i + 1. Return the largest total time of a dependency chain.
                long long solve(const vector<long long>& t, const vector<pair<int, int>>& deps) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<long long> t(n);
                    for (auto& x : t) cin >> x;
                    vector<pair<int, int>> deps(m);
                    for (auto& [u, v] : deps) cin >> u >> v;
                    cout << solve(t, deps) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // t[i] is the time of job i + 1. Return the largest total time of a dependency chain.
                    static long solve(long[] t, int[][] deps) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        long[] t = new long[n];
                        for (int i = 0; i < n; i++) t[i] = ni();
                        int[][] deps = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            deps[i][0] = ni();
                            deps[i][1] = ni();
                        }
                        System.out.println(solve(t, deps));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(t: list[int], deps: list[tuple[int, int]]) -> int:
                    n = len(t)
                    out: list[list[int]] = [[] for _ in range(n + 1)]
                    indeg = [0] * (n + 1)
                    for u, v in deps:
                        out[u].append(v)
                        indeg[v] += 1
                    best = [0] + t[:]
                    queue = [v for v in range(1, n + 1) if indeg[v] == 0]
                    for u in queue:  # Kahn's algorithm; queue grows while we walk it
                        for v in out[u]:
                            if best[u] + t[v - 1] > best[v]:
                                best[v] = best[u] + t[v - 1]
                            indeg[v] -= 1
                            if indeg[v] == 0:
                                queue.append(v)
                    return max(best)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    t = [int(x) for x in data[2 : 2 + n]]
                    nums = list(map(int, data[2 + n : 2 + n + 2 * m]))
                    deps = [(nums[2 * i], nums[2 * i + 1]) for i in range(m)]
                    print(solve(t, deps))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                long long solve(const vector<long long>& t, const vector<pair<int, int>>& deps) {
                    int n = t.size();
                    vector<vector<int>> out(n + 1);
                    vector<int> indeg(n + 1, 0);
                    for (auto [u, v] : deps) {
                        out[u].push_back(v);
                        indeg[v]++;
                    }
                    vector<long long> best(n + 1, 0);
                    vector<int> queue;
                    for (int v = 1; v <= n; v++) {
                        best[v] = t[v - 1];
                        if (indeg[v] == 0) queue.push_back(v);
                    }
                    for (int i = 0; i < (int)queue.size(); i++) {
                        int u = queue[i];
                        for (int v : out[u]) {
                            best[v] = max(best[v], best[u] + t[v - 1]);
                            if (--indeg[v] == 0) queue.push_back(v);
                        }
                    }
                    return *max_element(best.begin(), best.end());
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<long long> t(n);
                    for (auto& x : t) cin >> x;
                    vector<pair<int, int>> deps(m);
                    for (auto& [u, v] : deps) cin >> u >> v;
                    cout << solve(t, deps) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long solve(long[] t, int[][] deps) {
                        int n = t.length, m = deps.length;
                        int[] head = new int[n + 1], nxt = new int[m], to = new int[m], indeg = new int[n + 1];
                        Arrays.fill(head, -1);
                        for (int i = 0; i < m; i++) {
                            to[i] = deps[i][1];
                            nxt[i] = head[deps[i][0]];
                            head[deps[i][0]] = i;
                            indeg[deps[i][1]]++;
                        }
                        long[] best = new long[n + 1];
                        int[] queue = new int[n];
                        int qt = 0;
                        for (int v = 1; v <= n; v++) {
                            best[v] = t[v - 1];
                            if (indeg[v] == 0) queue[qt++] = v;
                        }
                        long ans = 0;
                        for (int qh = 0; qh < qt; qh++) {
                            int u = queue[qh];
                            ans = Math.max(ans, best[u]);
                            for (int e = head[u]; e != -1; e = nxt[e]) {
                                int v = to[e];
                                best[v] = Math.max(best[v], best[u] + t[v - 1]);
                                if (--indeg[v] == 0) queue[qt++] = v;
                            }
                        }
                        return ans;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        long[] t = new long[n];
                        for (int i = 0; i < n; i++) t[i] = ni();
                        int[][] deps = new int[m][2];
                        for (int i = 0; i < m; i++) {
                            deps[i][0] = ni();
                            deps[i][1] = ni();
                        }
                        System.out.println(solve(t, deps));
                    }
                }
            """,
        },
        tests=[
            "4 4\n3 2 4 1\n1 2\n1 3\n2 4\n3 4",
            "3 0\n5 9 2",
            "1 0\n7",
            "5 4\n1 1 1 1 1\n1 2\n2 3\n3 4\n4 5",
            "5 5\n10 1 1 1 1\n2 1\n3 2\n4 3\n5 4\n5 1",
            "6 6\n1000000000 1000000000 1000000000 1 1 1\n4 1\n1 2\n2 3\n5 2\n6 3\n4 5",
            "4 4\n2 3 4 5\n4 3\n3 2\n2 1\n4 3",
            "7 6\n5 1 1 1 1 1 9\n1 7\n2 3\n3 4\n4 5\n5 6\n6 7",
        ],
        big=_dag_big,
    ),
    # ------------------------------------------------------------------ Prim on dense graph
    problem(
        id="cp-prim-dense-solar-wiring",
        title="Cheapest wiring for solar panels",
        difficulty="medium",
        track="cp",
        patterns=["graphs", "mst", "greedy"],
        related=["cp-gr-mst"],
        statement="""
            A farm installs `n` solar panels at points `(x_i, y_i)` on a grid of fields. Cables must run along the
            field boundaries, so a cable between panels `i` and `j` costs their **Manhattan distance**
            `|x_i - x_j| + |y_i - y_j|` rupees. Any two panels can be wired directly.

            Print the least total cost of cables that connects all panels into one network (directly or through
            other panels).
        """,
        input_format="The first line has `n`. Each of the next `n` lines has `x_i y_i`.",
        output_format="Print the minimum total cost.",
        constraints=["1 ≤ n ≤ 2000", "0 ≤ x_i, y_i ≤ 10^6", "panels may share a point"],
        hints=[
            "This is a minimum spanning tree on a complete graph with about n²/2 ≈ 2·10^6 edges. Listing and sorting them all for Kruskal is heavy; there's a cleaner fit for dense graphs.",
            "Prim's algorithm grows one tree. Keep, for every panel outside it, the cheapest cable to any panel inside.",
            "Without a heap: each round, pick the outside panel with the smallest such cost (O(n) scan), add it, and update every outside panel's cost using the newly added panel (O(n)). n rounds give O(n²).",
        ],
        approach="""
            We need a **minimum spanning tree** of the complete graph whose edge costs are Manhattan distances.

            **Prim's algorithm, array version.** Start the tree with panel 0. Keep `best[v]`, the cheapest cable
            from outside panel `v` to any panel already in the tree (initially the distance to panel 0). Repeat
            `n - 1` times:

            1. scan the outside panels for the smallest `best[v]`, add that cost to the answer, and move `v` into
               the tree;
            2. for every outside panel `w`, set `best[w] = min(best[w], dist(v, w))`.

            The cut property makes this correct: the cheapest edge leaving the current tree always belongs to some
            MST. Both steps are O(n) per round, so the total is **O(n²)** time and O(n) memory, with no edge list.
            A heap-based Prim or Kruskal would handle all ~n² edges and add a log factor, which is worse on a
            complete graph.

            Traps: the total can reach about 2000 × 2·10^6 = 4·10^9, which overflows 32-bit; and `n = 1` needs no
            cables at all.
        """,
        complexity="O(n²) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(points: list[tuple[int, int]]) -> int:
                    # Return the minimum spanning tree cost with Manhattan-distance edges.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + 2 * n]))
                    print(solve([(nums[2 * i], nums[2 * i + 1]) for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the minimum spanning tree cost with Manhattan-distance edges.
                long long solve(const vector<pair<int, int>>& points) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<pair<int, int>> points(n);
                    for (auto& [x, y] : points) cin >> x >> y;
                    cout << solve(points) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the minimum spanning tree cost with Manhattan-distance edges.
                    static long solve(int[] xs, int[] ys) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] xs = new int[n], ys = new int[n];
                        for (int i = 0; i < n; i++) {
                            xs[i] = ni();
                            ys[i] = ni();
                        }
                        System.out.println(solve(xs, ys));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(points: list[tuple[int, int]]) -> int:
                    x0, y0 = points[0]
                    rest = points[1:]  # panels still outside the tree
                    best = [abs(x - x0) + abs(y - y0) for x, y in rest]
                    total = 0
                    while rest:
                        j = min(range(len(best)), key=best.__getitem__)
                        total += best[j]
                        vx, vy = rest[j]
                        rest[j], best[j] = rest[-1], best[-1]  # remove j in O(1)
                        rest.pop()
                        best.pop()
                        best = [min(b, abs(x - vx) + abs(y - vy)) for b, (x, y) in zip(best, rest)]
                    return total


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + 2 * n]))
                    print(solve([(nums[2 * i], nums[2 * i + 1]) for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                long long solve(const vector<pair<int, int>>& points) {
                    int n = points.size();
                    vector<long long> best(n, LLONG_MAX);
                    vector<char> inTree(n, 0);
                    best[0] = 0;
                    long long total = 0;
                    for (int round = 0; round < n; round++) {
                        int v = -1;
                        for (int w = 0; w < n; w++)
                            if (!inTree[w] && (v == -1 || best[w] < best[v])) v = w;
                        inTree[v] = 1;
                        total += best[v];
                        for (int w = 0; w < n; w++) {
                            if (inTree[w]) continue;
                            long long d = (long long)abs(points[v].first - points[w].first) + abs(points[v].second - points[w].second);
                            best[w] = min(best[w], d);
                        }
                    }
                    return total;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<pair<int, int>> points(n);
                    for (auto& [x, y] : points) cin >> x >> y;
                    cout << solve(points) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long solve(int[] xs, int[] ys) {
                        int n = xs.length;
                        long[] best = new long[n];
                        Arrays.fill(best, Long.MAX_VALUE);
                        boolean[] inTree = new boolean[n];
                        best[0] = 0;
                        long total = 0;
                        for (int round = 0; round < n; round++) {
                            int v = -1;
                            for (int w = 0; w < n; w++)
                                if (!inTree[w] && (v == -1 || best[w] < best[v])) v = w;
                            inTree[v] = true;
                            total += best[v];
                            for (int w = 0; w < n; w++) {
                                if (inTree[w]) continue;
                                long d = (long) Math.abs(xs[v] - xs[w]) + Math.abs(ys[v] - ys[w]);
                                if (d < best[w]) best[w] = d;
                            }
                        }
                        return total;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] xs = new int[n], ys = new int[n];
                        for (int i = 0; i < n; i++) {
                            xs[i] = ni();
                            ys[i] = ni();
                        }
                        System.out.println(solve(xs, ys));
                    }
                }
            """,
        },
        tests=[
            "4\n0 0\n2 0\n2 2\n0 2",
            "5\n0 0\n2 2\n3 10\n5 2\n7 0",
            "1\n500 500",
            "3\n7 7\n7 7\n7 7",
            "4\n0 0\n1 0\n2 0\n10 0",
            "2\n0 0\n1000000 1000000",
            "6\n0 0\n0 5\n5 0\n5 5\n2 3\n3 2",
            "3\n0 1000000\n1000000 0\n0 0",
        ],
        big=_prim_big,
    ),
    # ------------------------------------------------------------------ bipartite matching
    problem(
        id="cp-kuhn-intern-project-matching",
        title="Matching interns to projects",
        difficulty="hard",
        track="cp",
        patterns=["graphs", "bipartite-matching", "dfs"],
        related=["cp-gr-flows"],
        statement="""
            A startup has `L` interns and `R` projects. Each intern has listed the projects they are able to do.
            Every project can take **at most one** intern, and every intern works on at most one project.

            Print the largest number of interns that can be given a project they are able to do.
        """,
        input_format="""
            The first line has `L`, `R` and `k`. Each of the next `k` lines has `a b`: intern `a` can do project `b`.
        """,
        output_format="Print the maximum number of intern–project pairs.",
        constraints=["1 ≤ L, R ≤ 300", "0 ≤ k ≤ 6000", "1 ≤ a ≤ L, 1 ≤ b ≤ R, and each pair appears at most once"],
        hints=[
            "Greedily giving each intern the first free project can get stuck: an earlier intern may be sitting on the only project a later intern can do, while having other options.",
            "When intern `a` finds every project taken, try to move the current holder of one of them to a different project, and so on: that's an augmenting path.",
            "Kuhn's algorithm: for each intern, run a DFS `try(a)` with a fresh `visited` set of projects. For each project `b` of `a` not yet visited, mark it; if `b` is free or `try(owner[b])` succeeds, give `b` to `a`.",
        ],
        approach="""
            This is **maximum bipartite matching** (interns on one side, projects on the other).

            **Kuhn's algorithm** builds the matching one intern at a time. `owner[b]` is the intern holding project
            `b` (or none). To place intern `a`, run `try(a)`: for every project `b` that `a` can do and that hasn't
            been visited in this attempt, mark `b` visited; if `b` is free, or its owner can be moved somewhere else
            by `try(owner[b])`, then set `owner[b] = a` and report success.

            A successful `try` walks an **augmenting path**: free intern → project → its owner → another project →
            … → a free project. Flipping every pair along it raises the matching size by one. **Berge's lemma** says
            a matching is maximum exactly when no augmenting path exists, and one attempt from each intern is enough:
            an intern who fails once can never succeed later in this order.

            Each attempt is a DFS over at most all `k` edges, so the total is **O(L · k)**, about 2·10^6 here.

            Hopcroft–Karp (O(k·√(L + R))) or max-flow also solve it, and are worth knowing for bigger inputs.

            Traps: reset `visited` for every new intern (not inside the recursion), and mark a project before
            recursing into its owner, or the search can loop.
        """,
        complexity="O(L · k) time, O(L + R + k) space",
        starter={
            "python": """
                import sys


                def solve(L: int, R: int, pairs: list[tuple[int, int]]) -> int:
                    # Return the size of a maximum matching between interns 1..L and projects 1..R.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    L, R, k = int(data[0]), int(data[1]), int(data[2])
                    nums = list(map(int, data[3 : 3 + 2 * k]))
                    pairs = [(nums[2 * i], nums[2 * i + 1]) for i in range(k)]
                    print(solve(L, R, pairs))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the size of a maximum matching between interns 1..L and projects 1..R.
                int solve(int L, int R, const vector<pair<int, int>>& pairs) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int L, R, k;
                    cin >> L >> R >> k;
                    vector<pair<int, int>> pairs(k);
                    for (auto& [a, b] : pairs) cin >> a >> b;
                    cout << solve(L, R, pairs) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the size of a maximum matching between interns 1..L and projects 1..R.
                    static int solve(int L, int R, int[][] pairs) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int L = ni(), R = ni(), k = ni();
                        int[][] pairs = new int[k][2];
                        for (int i = 0; i < k; i++) {
                            pairs[i][0] = ni();
                            pairs[i][1] = ni();
                        }
                        System.out.println(solve(L, R, pairs));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(L: int, R: int, pairs: list[tuple[int, int]]) -> int:
                    can: list[list[int]] = [[] for _ in range(L + 1)]
                    for a, b in pairs:
                        can[a].append(b)
                    owner = [0] * (R + 1)  # 0 = free
                    visited = [0] * (R + 1)  # stamp of the attempt that last visited each project

                    def try_place(a: int, stamp: int) -> bool:
                        for b in can[a]:
                            if visited[b] != stamp:
                                visited[b] = stamp
                                if owner[b] == 0 or try_place(owner[b], stamp):
                                    owner[b] = a
                                    return True
                        return False

                    return sum(try_place(a, a) for a in range(1, L + 1))


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    L, R, k = int(data[0]), int(data[1]), int(data[2])
                    nums = list(map(int, data[3 : 3 + 2 * k]))
                    pairs = [(nums[2 * i], nums[2 * i + 1]) for i in range(k)]
                    print(solve(L, R, pairs))


                sys.setrecursionlimit(10000)
                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<vector<int>> can;
                vector<int> owner, visited;

                bool tryPlace(int a, int stamp) {
                    for (int b : can[a]) {
                        if (visited[b] == stamp) continue;
                        visited[b] = stamp;
                        if (owner[b] == 0 || tryPlace(owner[b], stamp)) {
                            owner[b] = a;
                            return true;
                        }
                    }
                    return false;
                }

                int solve(int L, int R, const vector<pair<int, int>>& pairs) {
                    can.assign(L + 1, {});
                    for (auto [a, b] : pairs) can[a].push_back(b);
                    owner.assign(R + 1, 0);
                    visited.assign(R + 1, 0);
                    int matched = 0;
                    for (int a = 1; a <= L; a++) matched += tryPlace(a, a);
                    return matched;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int L, R, k;
                    cin >> L >> R >> k;
                    vector<pair<int, int>> pairs(k);
                    for (auto& [a, b] : pairs) cin >> a >> b;
                    cout << solve(L, R, pairs) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static List<List<Integer>> can;
                    static int[] owner, visited;

                    static boolean tryPlace(int a, int stamp) {
                        for (int b : can.get(a)) {
                            if (visited[b] == stamp) continue;
                            visited[b] = stamp;
                            if (owner[b] == 0 || tryPlace(owner[b], stamp)) {
                                owner[b] = a;
                                return true;
                            }
                        }
                        return false;
                    }

                    static int solve(int L, int R, int[][] pairs) {
                        can = new ArrayList<>();
                        for (int a = 0; a <= L; a++) can.add(new ArrayList<>());
                        for (int[] p : pairs) can.get(p[0]).add(p[1]);
                        owner = new int[R + 1];
                        visited = new int[R + 1];
                        int matched = 0;
                        for (int a = 1; a <= L; a++) if (tryPlace(a, a)) matched++;
                        return matched;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int L = ni(), R = ni(), k = ni();
                        int[][] pairs = new int[k][2];
                        for (int i = 0; i < k; i++) {
                            pairs[i][0] = ni();
                            pairs[i][1] = ni();
                        }
                        System.out.println(solve(L, R, pairs));
                    }
                }
            """,
        },
        tests=[
            "3 3 5\n1 1\n1 2\n1 3\n2 1\n3 2",
            "4 4 7\n1 1\n2 1\n2 2\n3 2\n3 3\n4 3\n4 4",
            "2 2 0",
            "1 1 1\n1 1",
            "3 1 3\n1 1\n2 1\n3 1",
            "3 5 4\n1 5\n2 5\n3 5\n3 4",
            "5 5 8\n1 1\n1 2\n2 1\n3 1\n3 2\n4 3\n5 3\n5 4",
            "4 3 6\n1 1\n2 1\n3 2\n3 3\n4 2\n4 3",
        ],
        big=_match_big,
    ),
]

from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 4,
    "id": "cp-ds",
    "title": "Data structures for contests",
    "goal": "Answer range queries and updates quickly with the standard contest data structures.",
}

# Shared C++ headers for checks that need a struct (full programs, so they carry their own includes).
_BIT = """#include <bits/stdc++.h>
using namespace std;
struct BIT {
    int n;
    vector<long long> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    void add(int i, long long v) { for (; i <= n; i += i & -i) t[i] += v; }
    long long sum(int i) { long long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
};
"""

_DSU = """#include <bits/stdc++.h>
using namespace std;
struct DSU {
    vector<int> p, sz;
    DSU(int n) : p(n), sz(n, 1) { iota(p.begin(), p.end(), 0); }
    int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
    bool unite(int a, int b) {
        a = find(a), b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        p[b] = a, sz[a] += sz[b];
        return true;
    }
};
"""



def _lazy(right_len: str) -> str:
    """A range-add, range-sum lazy segment tree; `right_len` is the right child's length expression."""
    return """#include <bits/stdc++.h>
using namespace std;
int n;
vector<long long> sum_, lz;
void applyTag(int v, int len, long long x) { sum_[v] += x * len; lz[v] += x; }
void push(int v, int lo, int hi) {
    if (lz[v] == 0) return;
    int mid = (lo + hi) / 2;
    applyTag(2 * v, mid - lo + 1, lz[v]);
    applyTag(2 * v + 1, """ + right_len + """, lz[v]);
    lz[v] = 0;
}
void update(int v, int lo, int hi, int l, int r, long long x) {
    if (r < lo || hi < l) return;
    if (l <= lo && hi <= r) { applyTag(v, hi - lo + 1, x); return; }
    push(v, lo, hi);
    int mid = (lo + hi) / 2;
    update(2 * v, lo, mid, l, r, x);
    update(2 * v + 1, mid + 1, hi, l, r, x);
    sum_[v] = sum_[2 * v] + sum_[2 * v + 1];
}
long long query(int v, int lo, int hi, int l, int r) {
    if (r < lo || hi < l) return 0;
    if (l <= lo && hi <= r) return sum_[v];
    push(v, lo, hi);
    int mid = (lo + hi) / 2;
    return query(2 * v, lo, mid, l, r) + query(2 * v + 1, mid + 1, hi, l, r);
}
int main() {
    n = 7;
    sum_.assign(4 * n, 0);
    lz.assign(4 * n, 0);
    update(1, 0, n - 1, 0, 4, 3);
    update(1, 0, n - 1, 3, 6, 2);
    cout << query(1, 0, n - 1, 0, 6) << " " << query(1, 0, n - 1, 3, 4) << " " << query(1, 0, n - 1, 5, 6) << "\\n";
}
"""


def _mo(remove_cond: str) -> str:
    """Mo's algorithm counting distinct values; `remove_cond` is the test in removeAt."""
    return """#include <bits/stdc++.h>
using namespace std;
vector<int> a{1, 2, 1, 3, 2, 2, 4};
vector<int> cnt(5, 0);
int distinct = 0;
void addAt(int i) { if (cnt[a[i]]++ == 0) distinct++; }
void removeAt(int i) { if (""" + remove_cond + """ == 0) distinct--; }
int main() {
    vector<array<int, 3>> q{{0, 2, 0}, {1, 5, 1}, {3, 6, 2}};    // {l, r, index}
    int B = 2;
    sort(q.begin(), q.end(), [&](auto& x, auto& y) { return x[0] / B != y[0] / B ? x[0] / B < y[0] / B : x[1] < y[1]; });
    vector<int> ans(q.size());
    int curL = 0, curR = -1;
    for (auto [l, r, idx] : q) {
        while (curL > l) addAt(--curL);
        while (curR < r) addAt(++curR);
        while (curL < l) removeAt(curL++);
        while (curR > r) removeAt(curR--);
        ans[idx] = distinct;
    }
    for (int x : ans) cout << x << " ";
    cout << "\\n";
}
"""


def _hash(pw_index: str) -> str:
    """Prefix polynomial hash comparing substrings of "cabab"; `pw_index` is the power used in get()."""
    return md("""
        string s = "cabab";
        const long long M = 1000000007, B = 131;
        vector<long long> h(s.size() + 1, 0), pw(s.size() + 1, 1);
        for (size_t i = 0; i < s.size(); i++) h[i + 1] = (h[i] * B + s[i]) % M, pw[i + 1] = pw[i] * B % M;
        auto get = [&](int l, int r) { return (h[r] - h[l] * pw[""" + pw_index + """] % M + M) % M; };   // [l, r)
        cout << (get(1, 3) == get(3, 5)) << " " << (get(1, 3) == get(2, 4)) << "\\n";
        """)


def _treap(right_k: str) -> str:
    """An implicit treap that reverses a[2..5] of 1..8; `right_k` is the k passed into the right subtree in split."""
    return """#include <bits/stdc++.h>
using namespace std;
mt19937 rng(12345);
struct Node {
    int val, pri, sz;
    bool rev;
    Node *l, *r;
    Node(int v) : val(v), pri(rng()), sz(1), rev(false), l(nullptr), r(nullptr) {}
};
int sz(Node* t) { return t ? t->sz : 0; }
void pull(Node* t) { t->sz = 1 + sz(t->l) + sz(t->r); }
void push(Node* t) {
    if (t && t->rev) {
        swap(t->l, t->r);
        if (t->l) t->l->rev = !t->l->rev;
        if (t->r) t->r->rev = !t->r->rev;
        t->rev = false;
    }
}
void split(Node* t, int k, Node*& a, Node*& b) {     // first k elements go to a
    if (!t) { a = b = nullptr; return; }
    push(t);
    if (sz(t->l) < k) { split(t->r, """ + right_k + """, t->r, b); a = t; }
    else { split(t->l, k, a, t->l); b = t; }
    pull(t);
}
Node* merge(Node* a, Node* b) {
    if (!a || !b) return a ? a : b;
    if (a->pri > b->pri) { push(a); a->r = merge(a->r, b); pull(a); return a; }
    push(b); b->l = merge(a, b->l); pull(b); return b;
}
void print(Node* t) { if (!t) return; push(t); print(t->l); cout << t->val << " "; print(t->r); }
int main() {
    Node* root = nullptr;
    for (int i = 1; i <= 8; i++) root = merge(root, new Node(i));
    auto reverseRange = [&](int l, int r) {         // 0-based, inclusive
        Node *a, *b, *c;
        split(root, l, a, b);
        split(b, r - l + 1, b, c);
        if (b) b->rev = !b->rev;
        root = merge(merge(a, b), c);
    };
    reverseRange(2, 5);
    print(root);
    cout << "\\n";
}
"""


_PBDS = """#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
#include <ext/pb_ds/tree_policy.hpp>
using namespace std;
using namespace __gnu_pbds;
template <class T>
using ordered_set = tree<T, null_type, less<T>, rb_tree_tag, tree_order_statistics_node_update>;
"""

TOPICS = [
    topic(
        "cp-ds-prefix-sparse", "Prefix sums, difference arrays and sparse tables", "core", 3, 5, 22,
        covers=[
            "1D and 2D prefix sums",
            "Difference arrays for offline range updates",
            "Sparse table for idempotent range queries (min, max, gcd)",
            "O(1) range minimum after O(n log n) build",
            "Binary lifting on arrays (k-th successor in O(log k))",
            "Choosing the simplest structure that works",
        ],
        brief=md("""
            - **Prefix sums:** `p[i + 1] = p[i] + a[i]`, then the sum of `a[l..r]` is `p[r + 1] - p[l]` in O(1). Size `p` as n + 1 with `p[0] = 0`.
            - **2D:** the rectangle sum is `P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]` (inclusion-exclusion).
            - **Difference array:** to add v to `a[l..r]` many times, do `d[l] += v; d[r + 1] -= v;` and take one prefix sum at the end. All updates must come before the reads.
            - **Sparse table:** `st[k][i]` = min of `a[i .. i + 2^k)`. Build O(n log n); a query uses two overlapping blocks of size `2^⌊log len⌋`: O(1).
            - Overlap is fine only for **idempotent** operations (min, max, gcd, AND, OR), not sum or XOR.
            - **Binary lifting:** `up[k][v]` = where you land after `2^k` steps; any number of steps takes O(log k) jumps.
            - **Trap:** a sparse table for range sums double-counts the overlap. Use prefix sums.
        """),
        deep=md("""
            ### Prefix sums
            Build once, answer any range sum in O(1). The leading zero removes the `l = 0` special case.

            ```cpp
            vector<long long> p(n + 1, 0);
            for (int i = 0; i < n; i++) p[i + 1] = p[i] + a[i];
            long long sum = p[r + 1] - p[l];      // a[l] + ... + a[r]
            ```

            The same trick works for counts ("how many even numbers in `[l, r]`"): prefix-sum an array of 0/1 flags. Use `long long`: 2·10⁵ values of 10⁹ already pass `int`.

            **2D prefix sums** store the sum of the top-left `i × j` rectangle. Building adds the cell, the block above and the block to the left, then subtracts the top-left block counted twice; a query does the reverse.

            ```cpp
            P[i + 1][j + 1] = g[i][j] + P[i][j + 1] + P[i + 1][j] - P[i][j];
            long long rect = P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1];
            ```

            ### Difference arrays
            The inverse of a prefix sum. Adding v to a whole range touches only two cells; one prefix sum at the end turns the marks into final values.

            ```cpp
            vector<long long> d(n + 1, 0);        // n + 1 so d[r + 1] exists when r = n - 1
            d[l] += v; d[r + 1] -= v;             // per update, O(1)
            for (int i = 1; i < n; i++) d[i] += d[i - 1];   // d[i] is now the total added to a[i]
            ```

            Typical use: "an IRCTC train has m bookings, each occupying seats on stations l..r; find the busiest stretch". In 2D, add at four corners. If queries arrive between updates, you need a Fenwick tree instead.

            ### Sparse tables
            For a **static** array, precompute minimums of every block whose length is a power of two:

            ```cpp
            int LOG = __lg(n) + 1;
            vector<vector<int>> st(LOG, vector<int>(n));
            st[0] = a;
            for (int k = 1; k < LOG; k++)
                for (int i = 0; i + (1 << k) <= n; i++)
                    st[k][i] = min(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);

            int query(int l, int r) {                  // inclusive
                int k = __lg(r - l + 1);
                return min(st[k][l], st[k][r - (1 << k) + 1]);
            }
            ```

            The two blocks `[l, l + 2^k)` and `(r - 2^k, r]` cover the range and may overlap. Taking a minimum twice doesn't change it, so the answer is exact. That property is **idempotence**: `f(x, x) = x`. Min, max, gcd, bitwise AND and OR qualify. Sum, product and XOR don't; for those either use prefix sums (sum, XOR) or split the range into disjoint power-of-two blocks in O(log n).

            Memory is n·log n values: 2·10⁵ × 18 ints is about 14 MB. Putting `k` as the outer index keeps each level contiguous, which is faster.

            ### Binary lifting on arrays
            When each position has one "next" position (a functional graph: next station, next greater element, where a pointer moves), store `up[k][v]` = position after `2^k` steps:

            ```cpp
            up[0] = nxt;
            for (int k = 1; k < LOG; k++)
                for (int v = 0; v < n; v++) up[k][v] = up[k - 1][up[k - 1][v]];
            // m steps: for each set bit k of m, v = up[k][v]
            ```

            That answers "where am I after 10¹⁸ steps" in 60 jumps. The same table finds the first point where a monotone condition fails (try the biggest jump that keeps it true), which is how LCA works on trees.

            ### Choose the simplest tool
            | situation | use |
            |---|---|
            | static array, range sum or count | prefix sums |
            | all range adds first, then reads | difference array |
            | static array, range min/max/gcd | sparse table |
            | point updates mixed with range sums | Fenwick tree |
            | range updates mixed with range queries | lazy segment tree |

            In a contest, the simplest correct structure is also the one with the fewest bugs.

            Use it when: the array doesn't change while you query it. That covers a surprising share of Div 2 B-D problems.
        """),
        interview=[
            card("How do you answer many range-sum queries on a fixed array?",
                 "Build a prefix array of size n + 1 with `p[0] = 0` in O(n); then `sum(l, r) = p[r + 1] - p[l]` is O(1) per query.",
                 twists=["Extend it to the sum of any sub-rectangle of an n × m grid. Why is there a `+ P[r1][c1]` term?",
                         "Count subarrays whose sum is exactly k using prefix sums. What extra structure do you need?"]),
            card("Why does a sparse table answer range minimum in O(1) but not range sum?",
                 "A query uses two power-of-two blocks that can overlap. Min is idempotent, so counting an element twice doesn't change the answer; a sum would count the overlap twice.",
                 twists=["Which of min, gcd, XOR and bitwise OR can use the overlapping trick?",
                         "How would you answer range sums with a sparse table anyway, and at what cost?"], trap=True),
            card("You get 10⁵ updates 'add v to a[l..r]' and then must print the final array. How?",
                 "A difference array: `d[l] += v`, `d[r + 1] -= v` per update, then one prefix sum. O(n + q) total instead of O(n·q).",
                 twists=["What changes if a query 'value of a[i]' can arrive between updates?"]),
            card("Each of n cities has one outgoing road. Where are you after k steps from city s, with k up to 10¹⁸?",
                 "Binary lifting: `up[j][v]` is the city after 2^j steps, built by composing the level below. Decompose k into bits and jump, O(log k) per query after O(n log k) build.",
                 twists=["Memory for n = 2·10⁵ and 60 levels of int?", "How would cycle detection solve one query without the table?"]),
            card("Sparse table or segment tree for range minimum?",
                 "Sparse table if the array never changes: O(1) queries, simple code. Segment tree if there are updates: O(log n) each, at the cost of O(log n) queries.",
                 twists=["What would break in a sparse table after a single point update?"]),
        ],
        checks=[
            predict("""
                vector<long long> a{3, 1, 4, 1, 5, 9};
                vector<long long> p(a.size() + 1, 0);
                for (int i = 0; i < (int)a.size(); i++) p[i + 1] = p[i] + a[i];
                cout << p[4] - p[1] << " " << p[6] - p[0] << "\\n";
                """, ["6 23", "9 23", "5 23", "6 22"], 0, "`p[4] - p[1]` is a[1] + a[2] + a[3] = 1 + 4 + 1; `p[6]` is the whole array."),
            predict("""
                int n = 6;
                vector<int> d(n + 1, 0);
                auto add = [&](int l, int r, int v) { d[l] += v; d[r + 1] -= v; };
                add(0, 2, 5); add(1, 4, 2); add(3, 5, 1);
                int run = 0;
                for (int i = 0; i < n; i++) { run += d[i]; cout << run << (i + 1 < n ? " " : "\\n"); }
                """, ["5 7 7 3 3 1", "5 7 7 2 3 1", "5 2 0 1 0 0", "5 7 7 3 3 3"], 0,
                    "The running sum of the difference marks is the total added to each index."),
            predict("""
                vector<int> a{7, 2, 9, 4, 3, 8, 6, 1};
                int n = a.size(), LOG = __lg(n) + 1;
                vector<vector<int>> st(LOG, vector<int>(n));
                st[0] = a;
                for (int k = 1; k < LOG; k++)
                    for (int i = 0; i + (1 << k) <= n; i++)
                        st[k][i] = min(st[k - 1][i], st[k - 1][i + (1 << (k - 1))]);
                auto query = [&](int l, int r) { int k = __lg(r - l + 1); return min(st[k][l], st[k][r - (1 << k) + 1]); };
                cout << query(2, 5) << " " << query(0, 7) << " " << query(5, 6) << "\\n";
                """, ["3 1 6", "4 1 6", "3 2 8", "3 1 8"], 0,
                    "[2, 5] holds 9 4 3 8; the whole array's minimum is 1; [5, 6] holds 8 6."),
            predict("""
                vector<vector<int>> g{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
                int n = 3, m = 3;
                vector<vector<int>> P(n + 1, vector<int>(m + 1, 0));
                for (int i = 0; i < n; i++)
                    for (int j = 0; j < m; j++)
                        P[i + 1][j + 1] = g[i][j] + P[i][j + 1] + P[i + 1][j] - P[i][j];
                auto rect = [&](int r1, int c1, int r2, int c2) { return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]; };
                cout << rect(1, 1, 2, 2) << " " << rect(0, 0, 2, 2) << "\\n";
                """, ["28 45", "24 45", "28 36", "12 45"], 0, "The bottom-right 2×2 block is 5 + 6 + 8 + 9; the whole grid sums to 45."),
            predict("""
                vector<int> nxt{3, 0, 4, 1, 2};
                int n = nxt.size(), LOG = 20;
                vector<vector<int>> up(LOG, vector<int>(n));
                up[0] = nxt;
                for (int k = 1; k < LOG; k++)
                    for (int i = 0; i < n; i++) up[k][i] = up[k - 1][up[k - 1][i]];
                auto jump = [&](int v, long long steps) { for (int k = 0; k < LOG; k++) if (steps >> k & 1) v = up[k][v]; return v; };
                cout << jump(0, 10) << " " << jump(2, 7) << " " << jump(1, 1000000) << "\\n";
                """, ["3 4 0", "1 2 3", "3 2 0", "0 4 1"], 0,
                    "0 → 3 → 1 → 0 is a 3-cycle and 2 → 4 → 2 a 2-cycle; 10 mod 3 = 1, 7 mod 2 = 1, 10⁶ mod 3 = 1."),
            concept("Which operation can a sparse table answer in O(1) with two overlapping blocks?",
                    ["gcd", "sum", "XOR", "product"], 0, "gcd(x, x) = x, so counting the overlap twice is harmless. The others change when an element is counted twice."),
            concept("A sparse table on n = 2·10⁵ ints stores about how many values?",
                    ["n · 18 ≈ 3.6·10⁶", "n ≈ 2·10⁵", "n² = 4·10¹⁰", "2n = 4·10⁵"], 0, "One row per power of two up to n: ⌊log₂ n⌋ + 1 = 18 rows."),
            review("An AI wrote this range-sum helper (values ≤ 100, n ≤ 1000). What's wrong?", """
                vector<int> pre(n);
                pre[0] = a[0];
                for (int i = 1; i < n; i++) pre[i] = pre[i - 1] + a[i];
                int rangeSum(int l, int r) {   // sum of a[l..r], 0-indexed
                    return pre[r] - pre[l - 1];
                }
                """, ["Line 5: l = 0 reads pre[-1]; use an n + 1 array with a leading 0", "Line 3: the loop should start at 0",
                      "Line 5: the sum overflows int at these limits", "Nothing is wrong"], 0,
                   "Queries starting at index 0 are out of bounds. The leading-zero version `p[r + 1] - p[l]` has no special case."),
            review("An AI applies m range additions with a difference array. It crashes on some tests. Why?", """
                vector<long long> d(n, 0);
                for (auto [l, r, v] : updates) {   // 0 <= l <= r < n
                    d[l] += v;
                    d[r + 1] -= v;
                }
                for (int i = 1; i < n; i++) d[i] += d[i - 1];
                """, ["Line 1: d needs n + 1 cells because r + 1 can be n", "Line 6: the prefix sum must go right to left",
                      "Line 3: v must be added at r, not l", "Nothing is wrong"], 0,
                   "When r = n - 1 the code writes d[n], one past the end. Size the array n + 1 (the last cell is simply never read)."),
            scenario("A Zomato-style dashboard has a fixed list of 10⁵ delivery times and must answer 10⁶ 'fastest delivery between order l and r' queries. Which structure?",
                     ["Sparse table: O(n log n) build, O(1) per minimum query", "Prefix sums of the times",
                      "Sort the list once and binary search", "A difference array"], 0,
                     "The data is static and min is idempotent, so a sparse table gives constant-time answers."),
            fill("Fill in the second mark so range additions come out right (prints `5 7 7 3 3 1`).", """
                int n = 6;
                vector<int> d(n + 1, 0);
                auto add = [&](int l, int r, int v) { d[l] += v; d[____] -= v; };
                add(0, 2, 5); add(1, 4, 2); add(3, 5, 1);
                int run = 0;
                for (int i = 0; i < n; i++) { run += d[i]; cout << run << (i + 1 < n ? " " : "\\n"); }
                """, ["r + 1", "r", "l + 1", "l"], 0,
                 "The addition must stop after index r, so it is cancelled at r + 1.", expect="5 7 7 3 3 1"),
            order("Put the lines in order: build prefix sums and print the sum of a[1..2] (prints 8).", [
                "vector<int> a{2, 7, 1, 8};",
                "vector<long long> p(a.size() + 1, 0);",
                "for (int i = 0; i < 4; i++) p[i + 1] = p[i] + a[i];",
                "cout << p[3] - p[1] << \"\\n\";",
            ], "The array first, then the prefix array sized from it, then the build, then the query.", expect="8"),
        ],
        hook=hook(
            "Prefix sums are the odometer in a car: to know how far you drove between Delhi and Jaipur, subtract the two readings instead of re-measuring the road. A sparse table is a set of map strips of length 1, 2, 4, 8 km; any stretch is covered by two strips laid over each other.",
            "Static data: prefix sums for sums, sparse tables for min and gcd.",
        ),
    ),
    topic(
        "cp-ds-fenwick", "Fenwick trees (BIT)", "interview", 3, 5, 24,
        covers=[
            "Point update, prefix query",
            "Range update, point query (and range update, range query with two BITs)",
            "Counting inversions",
            "Order statistics with a BIT (k-th smallest by descending powers of two)",
            "2D Fenwick",
            "Coordinate compression",
        ],
        brief=md("""
            - A **Fenwick tree** (binary indexed tree) keeps prefix sums under point updates: both operations are O(log n), in about 10 lines.
            - It's **1-indexed**. `t[i]` stores the sum of `a(i - lowbit(i), i]`, where `lowbit(i) = i & -i`.
            - Update climbs `i += i & -i`; query falls `i -= i & -i`. Range sum is `sum(r) - sum(l - 1)`.
            - **Range add, point query:** add v at l and -v at r + 1; the value at i is `sum(i)`.
            - **Inversions:** scan left to right; elements already seen that are bigger than `a[i]` are `i - sum(a[i])`.
            - **k-th smallest:** walk down powers of two from the top in O(log n).
            - Values up to 10⁹? **Compress** them to ranks 1..n first. 2D needs nested loops, O(log n · log m).
            - **Trap:** calling `add(0, v)` loops forever, because `0 & -0` is 0.
        """),
        deep=md("""
            ### How it works
            Every index i is responsible for a block ending at i whose length is its lowest set bit: `t[12]` (binary 1100) covers `a[9..12]`, `t[13]` covers just `a[13]`. A prefix sum strips the lowest bit repeatedly, visiting at most log n blocks; an update adds the lowest bit repeatedly, visiting every block that contains i.

            ```cpp
            struct BIT {
                int n;
                vector<long long> t;
                BIT(int n) : n(n), t(n + 1, 0) {}
                void add(int i, long long v) { for (; i <= n; i += i & -i) t[i] += v; }
                long long sum(int i) { long long s = 0; for (; i > 0; i -= i & -i) s += t[i]; return s; }
                long long sum(int l, int r) { return sum(r) - sum(l - 1); }
            };
            ```

            It needs an inverse operation (sum minus sum), so range **min** isn't a natural fit; use a segment tree or sparse table for that. Building from an array can be O(n): set `t[i] = a[i]`, then for each i push `t[i]` into `t[i + lowbit(i)]`.

            ### Range updates
            Store differences instead of values. Adding v to `[l, r]` becomes `add(l, v)` and `add(r + 1, -v)`; the current value of `a[i]` is then `sum(i)`. For range add **and** range sum, keep two trees B1, B2 and use `prefix(i) = sum1(i) * i - sum2(i)`, updating `B1` with `v` at l and `-v` at r + 1, and `B2` with `v·(l - 1)` at l and `-v·r` at r + 1.

            ### Counting inversions
            An inversion is a pair `i < j` with `a[i] > a[j]`. Scan left to right with a BIT over values:

            ```cpp
            long long inv = 0;                    // up to n(n-1)/2: about 2·10¹⁰ for n = 2·10⁵
            for (int i = 0; i < n; i++) {
                inv += i - bit.sum(a[i]);         // seen so far, minus those ≤ a[i]
                bit.add(a[i], 1);
            }
            ```

            The same loop counts "how many earlier UPI transactions were bigger than this one" or the minimum adjacent swaps to sort an array (which equals the inversion count).

            ### Coordinate compression
            A BIT's size is the value range. If values go up to 10⁹ but there are only n of them, replace each with its rank:

            ```cpp
            vector<int> s = a;
            sort(s.begin(), s.end());
            s.erase(unique(s.begin(), s.end()), s.end());
            for (int& x : a) x = lower_bound(s.begin(), s.end(), x) - s.begin() + 1;   // 1-based ranks
            ```

            Order is preserved, so every comparison-based question gives the same answer. Compress offline: collect every value that queries will mention too.

            ### Order statistics
            With `t` holding counts of values, the k-th smallest value is found by descending through powers of two, the binary-lifting idea applied to the implicit tree:

            ```cpp
            int kth(long long k) {                 // 1-based k, assumes 1 <= k <= total
                int pos = 0;
                for (int pw = 1 << __lg(n); pw; pw >>= 1)
                    if (pos + pw <= n && t[pos + pw] < k) { pos += pw; k -= t[pos]; }
                return pos + 1;
            }
            ```

            This is O(log n), not O(log² n) as with a binary search over `sum`. Together with insert/erase as `add(x, ±1)`, it's a multiset with rank queries, useful when pbds isn't available.

            ### 2D Fenwick
            Nest the loops: `for (x = i; x <= n; x += x & -x) for (y = j; y <= m; y += y & -y) t[x][y] += v;`. Updates and prefix-rectangle queries are O(log n · log m); a rectangle sum uses four prefix queries, like 2D prefix sums. Memory is n·m, so it fits up to about 2000 × 2000 of `long long`.

            ### Fenwick or segment tree?
            Fenwick: less code, smaller constant, half the memory, but only for invertible operations (sum, XOR, counts). A segment tree handles min, max, assignments, lazy ranges and descent on any condition. In an interview, Fenwick is the expected answer for "count smaller numbers after self" style questions.

            Use it when: point updates mix with prefix or range sums, or when counting pairs by order (inversions, ranks).
        """),
        interview=[
            card("Explain how a Fenwick tree answers a prefix sum.",
                 "`t[i]` stores the sum of the last `lowbit(i)` elements ending at i. The query adds `t[i]` and removes the lowest set bit until i is 0, so it touches at most log n blocks.",
                 twists=["Which elements does `t[12]` cover, and why?", "Why does a Fenwick tree start at index 1?"]),
            card("Count inversions in an array of 2·10⁵ values up to 10⁹.",
                 "Compress values to ranks, then scan left to right: add `i - sum(rank)` to the answer and insert the rank. O(n log n). Store the answer in `long long`.",
                 twists=["With duplicates, which query counts strictly greater earlier elements?",
                         "Merge sort also counts inversions. When would you prefer each?"]),
            card("How do you support 'add v to a[l..r]' and 'what is a[i]' with a BIT?",
                 "Store the difference array: `add(l, v)`, `add(r + 1, -v)`. The value of `a[i]` is the prefix sum up to i.",
                 twists=["Now queries ask for range sums too. What do you add?"]),
            card("Can a Fenwick tree answer range minimum queries?",
                 "Not in the usual way: range sum works because `sum(r) - sum(l - 1)` subtracts a prefix, and min has no inverse. Prefix minimum with only decreasing updates works, but general range min needs a segment tree or sparse table.",
                 twists=["Which operations does a BIT support out of the box: sum, XOR, gcd, max?"], trap=True),
            card("Find the k-th smallest element in a dynamic multiset of values ≤ 10⁶.",
                 "A BIT of counts over values; insert/erase is `add(x, ±1)`; the k-th smallest is found by descending powers of two in O(log n).",
                 twists=["Why is the binary search over `sum()` O(log² n) while the descent is O(log n)?"]),
        ],
        checks=[
            predict(_BIT + md("""
                int main() {
                    BIT b(5);
                    vector<int> a{5, 2, 7, 1, 3};
                    for (int i = 0; i < 5; i++) b.add(i + 1, a[i]);
                    cout << b.sum(3) << " ";
                    b.add(2, 10);
                    cout << b.sum(3) << " " << b.sum(5) - b.sum(1) << "\\n";
                }
                """), ["14 24 23", "14 24 13", "14 14 23", "9 24 23"], 0,
                    "5 + 2 + 7 = 14; adding 10 at index 2 changes every prefix that contains it."),
            predict("""
                for (int i = 1; i <= 8; i++) cout << (i & -i) << (i < 8 ? " " : "\\n");
                """, ["1 2 1 4 1 2 1 8", "1 2 3 4 5 6 7 8", "1 1 1 1 1 1 1 1", "0 1 0 2 0 1 0 3"], 0,
                    "`i & -i` keeps only the lowest set bit: the length of the block `t[i]` covers."),
            predict(_BIT + md("""
                int main() {
                    vector<int> a{3, 1, 2, 5, 4};
                    BIT b(5);
                    long long inv = 0;
                    for (int i = 0; i < 5; i++) { inv += i - b.sum(a[i]); b.add(a[i], 1); }
                    cout << inv << "\\n";
                }
                """), ["3", "2", "4", "7"], 0, "The inversions are (3,1), (3,2) and (5,4)."),
            predict(_BIT + md("""
                int main() {
                    BIT b(8);
                    for (int x : {4, 1, 4, 7}) b.add(x, 1);
                    auto kth = [&](long long k) {
                        int pos = 0;
                        for (int pw = 1 << __lg(b.n); pw; pw >>= 1)
                            if (pos + pw <= b.n && b.t[pos + pw] < k) { pos += pw; k -= b.t[pos]; }
                        return pos + 1;
                    };
                    cout << kth(1) << " " << kth(2) << " " << kth(3) << " " << kth(4) << "\\n";
                }
                """), ["1 4 4 7", "1 4 7 8", "1 1 4 7", "4 1 4 7"], 0,
                    "The multiset is {1, 4, 4, 7}; the descent finds each k-th smallest value."),
            predict(_BIT + md("""
                int main() {
                    BIT b(5);
                    auto rangeAdd = [&](int l, int r, long long v) { b.add(l, v); b.add(r + 1, -v); };
                    rangeAdd(2, 4, 3); rangeAdd(1, 2, 1);
                    for (int i = 1; i <= 5; i++) cout << b.sum(i) << (i < 5 ? " " : "\\n");
                }
                """), ["1 4 3 3 0", "1 4 3 3 3", "1 1 3 0 0", "4 4 3 3 0"], 0,
                    "With a difference array inside the BIT, each prefix sum is one element's value."),
            concept("In a Fenwick tree, which elements does `t[12]` cover?",
                    ["a[9..12]", "a[1..12]", "a[12] only", "a[12..15]"], 0, "12 is 1100 in binary; its lowest bit is 4, so it covers the 4 elements ending at 12."),
            review("An AI wrote a 0-indexed Fenwick update. Tests hang. Why?", """
                vector<long long> t(n, 0);
                void add(int i, long long v) {     // i is 0-based
                    for (; i < n; i += i & -i) t[i] += v;
                }
                """, ["Line 3: for i = 0, `i & -i` is 0, so the loop never ends; use 1-based indices",
                      "Line 1: t must be int, not long long", "Line 3: the loop should go `i -= i & -i`", "Nothing is wrong"], 0,
                   "The lowest-bit trick needs i > 0. Shift every index by one (store at i + 1)."),
            review("An AI counts inversions for n ≤ 2·10⁵. It passes small tests but fails large ones. Why?", """
                int inv = 0;
                for (int i = 0; i < n; i++) {
                    inv += i - bit.sum(a[i]);
                    bit.add(a[i], 1);
                }
                cout << inv << "\\n";
                """, ["Line 1: up to n(n-1)/2 ≈ 2·10¹⁰ inversions overflow int; use long long",
                      "Line 3: should be `bit.sum(a[i]) - i`", "Line 4: insert before querying", "Nothing is wrong"], 0,
                   "A reversed array of 2·10⁵ elements has about 2·10¹⁰ inversions, ten times int's limit."),
            scenario("You must count, for each of 2·10⁵ cricket scores (each up to 10⁹), how many earlier scores were higher. What do you do first?",
                     ["Coordinate-compress the scores to ranks 1..n, then use a BIT", "Allocate a BIT of size 10⁹",
                      "Use a 2D Fenwick", "Sort the scores and print their indices"], 0,
                     "A BIT's size is the value range; compressing keeps the order and shrinks it to n."),
            concept("A 2D Fenwick tree on an n × m grid does a point update in:",
                    ["O(log n · log m)", "O(n + m)", "O(log(n + m))", "O(n · m)"], 0, "Two nested lowbit loops, one per dimension."),
            fill("Fill in the query so it counts strictly greater earlier elements, with duplicates (prints 4).", _BIT + md("""
                int main() {
                    vector<int> a{2, 3, 2, 1};
                    int n = 3;
                    BIT b(n);
                    long long inv = 0;
                    for (int i = 0; i < 4; i++) { inv += i - b.sum(____); b.add(a[i], 1); }
                    cout << inv << "\\n";
                }
                """), ["a[i]", "a[i] - 1", "n", "i"], 0,
                 "`sum(a[i])` counts earlier values ≤ a[i], so i minus it counts the strictly greater ones. `a[i] - 1` would also count equal values.", expect="4"),
            order("Put the lines in order to compress values to 0-based ranks (prints `2 0 2 1`).", [
                "vector<int> v{40, 10, 40, 25};",
                "vector<int> s = v;",
                "sort(s.begin(), s.end());",
                "s.erase(unique(s.begin(), s.end()), s.end());",
                "for (int x : v) cout << lower_bound(s.begin(), s.end(), x) - s.begin() << \" \";",
                "cout << \"\\n\";",
            ], "Copy, sort, remove duplicates (unique needs sorted input), then look each value up.", expect="2 0 2 1"),
        ],
        hook=hook(
            "A Fenwick tree is a building's register desk system: desk 8 knows the total for floors 1-8, desk 12 for floors 9-12, desk 13 just floor 13. To total floors 1-13 you ask desks 13, 12 and 8, never more than log n desks.",
            "Climb with i += i & -i, fall with i -= i & -i, start at 1.",
        ),
    ),
    topic(
        "cp-ds-segment-tree", "Segment trees", "interview", 3, 6, 28,
        covers=[
            "Building, point update, range query",
            "Any associative combine: sum, min, gcd, matrix",
            "Iterative vs recursive implementations",
            "Finding the first index satisfying a condition (descent)",
            "Merging nodes with extra information (max subarray sum)",
            "Memory and constant factors",
        ],
        brief=md("""
            - A **segment tree** stores, for each node, the answer for a range; children split it in half. Build O(n), point update O(log n), range query O(log n).
            - Works for any **associative** combine with an identity: sum, min, max, gcd, XOR, matrix product, "best subarray" records. It doesn't need an inverse, unlike a Fenwick tree.
            - **Recursive** (node v, children 2v and 2v + 1) is flexible: lazy propagation, descent. Allocate `4n` nodes.
            - **Iterative** bottom-up (leaves at `n + i`, size `2n`) is short and about twice as fast.
            - **Descent:** find the first index with `a[i] ≥ x` by going left whenever the left child's max is big enough: O(log n).
            - A node can hold several fields (sum, best prefix, best suffix, best) as long as two nodes merge in O(1).
            - **Trap:** an iterative query for a non-commutative combine (matrices, strings) must keep a left and a right accumulator.
        """),
        deep=md("""
            ### Recursive version
            ```cpp
            int n;
            vector<long long> t;                     // size 4n
            void build(const vector<long long>& a, int v, int lo, int hi) {
                if (lo == hi) { t[v] = a[lo]; return; }
                int mid = (lo + hi) / 2;
                build(a, 2 * v, lo, mid);
                build(a, 2 * v + 1, mid + 1, hi);
                t[v] = t[2 * v] + t[2 * v + 1];
            }
            void update(int v, int lo, int hi, int pos, long long val) {
                if (lo == hi) { t[v] = val; return; }
                int mid = (lo + hi) / 2;
                if (pos <= mid) update(2 * v, lo, mid, pos, val);
                else update(2 * v + 1, mid + 1, hi, pos, val);
                t[v] = t[2 * v] + t[2 * v + 1];
            }
            long long query(int v, int lo, int hi, int l, int r) {
                if (r < lo || hi < l) return 0;                     // identity for sum
                if (l <= lo && hi <= r) return t[v];
                int mid = (lo + hi) / 2;
                return query(2 * v, lo, mid, l, r) + query(2 * v + 1, mid + 1, hi, l, r);
            }
            ```

            A query visits at most about four nodes per level, so O(log n). The out-of-range case must return the **identity**: 0 for sum, `LLONG_MAX` for min, 0 for gcd, the identity matrix for products.

            ### Iterative version
            ```cpp
            vector<long long> t(2 * n);
            for (int i = 0; i < n; i++) t[n + i] = a[i];
            for (int i = n - 1; i > 0; i--) t[i] = t[2 * i] + t[2 * i + 1];
            void update(int p, long long v) { for (t[p += n] = v; p > 1; p >>= 1) t[p >> 1] = t[p] + t[p ^ 1]; }
            long long query(int l, int r) {          // half-open [l, r)
                long long s = 0;
                for (l += n, r += n; l < r; l >>= 1, r >>= 1) {
                    if (l & 1) s += t[l++];
                    if (r & 1) s += t[--r];
                }
                return s;
            }
            ```

            It works for any n, not only powers of two. For a non-commutative combine, collect `resl = resl * t[l++]` and `resr = t[--r] * resr` separately and return `resl * resr`.

            ### Descent: first index meeting a condition
            "First day on which the stock price reaches x" or "leftmost seat block with at least k free seats": keep the max (or the count) per node and walk down.

            ```cpp
            int firstAtLeast(int v, int lo, int hi, long long x) {
                if (mx[v] < x) return -1;
                if (lo == hi) return lo;
                int mid = (lo + hi) / 2;
                if (mx[2 * v] >= x) return firstAtLeast(2 * v, lo, mid, x);
                return firstAtLeast(2 * v + 1, mid + 1, hi, x);
            }
            ```

            One path from root to leaf: O(log n). Binary searching over range-max queries would cost O(log² n). With a starting point l, first skip nodes that end before l, then descend into the first node whose max is big enough; it's still O(log n).

            ### Nodes with extra information
            The classic: maximum subarray sum with point updates. Each node keeps four numbers.

            ```cpp
            struct Node { long long sum, pre, suf, best; };
            Node combine(const Node& L, const Node& R) {
                return {L.sum + R.sum,
                        max(L.pre, L.sum + R.pre),
                        max(R.suf, R.sum + L.suf),
                        max({L.best, R.best, L.suf + R.pre})};
            }
            ```

            The test for any such design: can two children's records produce the parent's record in O(1)? Other examples: count of distinct runs, longest run of equal values, a 2×2 matrix for linear recurrences (Fibonacci-style range jumps), or a hash of the segment for palindrome checks.

            ### Memory and constant factors
            | version | nodes | notes |
            |---|---|---|
            | recursive | 4n | simplest to extend |
            | iterative | 2n | fastest, no recursion |
            | pointer / dynamic | 2 per touched node | huge index ranges |

            For 2·10⁵ `long long` values, 4n is 6.4 MB: no problem. Speed matters more: avoid `vector<Node>` copies in `combine` (pass by `const&`), keep queries iterative when the time limit is tight, and use `int` fields where values fit.

            Use it when: you need range queries with updates and the operation is associative but not invertible, or you need to search by a condition.
        """),
        interview=[
            card("Why does a segment tree query take O(log n)?",
                 "At each level, at most two nodes are partly covered by the query range, so at most about four nodes per level are visited, and there are log n levels.",
                 twists=["Why does the recursive version allocate 4n nodes and not 2n?"]),
            card("What property must the combine operation have?",
                 "Associativity, plus an identity for empty ranges. It doesn't need commutativity or an inverse, which is why min, gcd and matrix products work.",
                 twists=["Is 'average' a valid combine? What would you store instead?", "Which part of the iterative query breaks for matrix multiplication?"], trap=True),
            card("Design a structure for point updates and 'maximum subarray sum in [l, r]'.",
                 "A segment tree whose node stores sum, best prefix, best suffix and best overall; the parent's best is the max of both children's best and left suffix plus right prefix.",
                 twists=["Why can't a node store just the best sum?"]),
            card("Find the first index i ≥ l with a[i] ≥ x, with updates.",
                 "Store range max in a segment tree and descend: skip ranges that end before l or whose max is below x, then go left-first. O(log n) per query.",
                 twists=["What's the cost if you binary search with range-max queries instead?"]),
            card("Fenwick tree or segment tree?",
                 "Fenwick for invertible operations like sums and counts: shorter and faster. Segment tree for min/max/gcd, non-commutative combines, descent, and lazy range updates.",
                 twists=["Can you do range assignment with a Fenwick tree?"]),
        ],
        checks=[
            predict("""
                int n = 6;
                vector<long long> a{5, 3, 8, 6, 1, 4};
                vector<long long> t(2 * n);
                for (int i = 0; i < n; i++) t[n + i] = a[i];
                for (int i = n - 1; i > 0; i--) t[i] = t[2 * i] + t[2 * i + 1];
                auto update = [&](int p, long long v) { for (t[p += n] = v; p > 1; p >>= 1) t[p >> 1] = t[p] + t[p ^ 1]; };
                auto query = [&](int l, int r) { long long s = 0; for (l += n, r += n; l < r; l >>= 1, r >>= 1) { if (l & 1) s += t[l++]; if (r & 1) s += t[--r]; } return s; };
                cout << query(1, 4) << " ";
                update(2, 0);
                cout << query(0, 6) << "\\n";
                """, ["17 19", "22 19", "17 27", "11 19"], 0,
                    "The query is half-open: [1, 4) is 3 + 8 + 6. After setting a[2] to 0 the total is 19."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                int n;
                vector<int> mx;
                void build(const vector<int>& a, int v, int lo, int hi) {
                    if (lo == hi) { mx[v] = a[lo]; return; }
                    int mid = (lo + hi) / 2;
                    build(a, 2 * v, lo, mid); build(a, 2 * v + 1, mid + 1, hi);
                    mx[v] = max(mx[2 * v], mx[2 * v + 1]);
                }
                int firstAtLeast(int v, int lo, int hi, int x) {
                    if (mx[v] < x) return -1;
                    if (lo == hi) return lo;
                    int mid = (lo + hi) / 2;
                    if (mx[2 * v] >= x) return firstAtLeast(2 * v, lo, mid, x);
                    return firstAtLeast(2 * v + 1, mid + 1, hi, x);
                }
                int main() {
                    vector<int> a{2, 7, 1, 9, 4, 8};
                    n = a.size();
                    mx.assign(4 * n, 0);
                    build(a, 1, 0, n - 1);
                    cout << firstAtLeast(1, 0, n - 1, 8) << " " << firstAtLeast(1, 0, n - 1, 5) << " " << firstAtLeast(1, 0, n - 1, 10) << "\\n";
                }
                """, ["3 1 -1", "5 1 -1", "3 1 5", "3 4 -1"], 0,
                    "The descent goes left whenever the left half's max is big enough, so it finds the leftmost index."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Node { long long sum, pre, suf, best; };
                Node leaf(long long x) { return {x, x, x, x}; }
                Node combine(const Node& L, const Node& R) {
                    return {L.sum + R.sum, max(L.pre, L.sum + R.pre), max(R.suf, R.sum + L.suf), max({L.best, R.best, L.suf + R.pre})};
                }
                int main() {
                    vector<long long> a{2, -5, 3, 4, -1, 2};
                    auto fold = [&](int l, int r) { Node acc = leaf(a[l]); for (int i = l + 1; i <= r; i++) acc = combine(acc, leaf(a[i])); return acc; };
                    cout << fold(0, 5).best << " " << fold(0, 2).best << " " << fold(3, 5).pre << "\\n";
                }
                """, ["8 3 5", "7 3 5", "8 2 5", "8 3 4"], 0,
                    "The best subarray overall is 3 4 -1 2; in {2, -5, 3} it is 3; the best prefix of {4, -1, 2} is the whole thing, 5."),
            concept("Which combine can a segment tree use directly but a plain Fenwick tree can't use for arbitrary ranges?",
                    ["min", "sum", "XOR", "count"], 0, "Fenwick range queries subtract prefixes; min has no inverse. A segment tree only needs associativity."),
            concept("Why does a recursive segment tree allocate about 4n nodes?",
                    ["For n not a power of two, heap-style indices can reach just under 4n", "Each node stores four values",
                     "Lazy tags need two extra copies", "It doesn't; 2n always suffices for 2v / 2v + 1 indexing"], 0,
                    "The tree's height is ⌈log₂ n⌉, so indices go up to 2^(⌈log₂ n⌉ + 1), which is below 4n."),
            concept("What must a recursive range query return for a node completely outside [l, r] when the combine is gcd?",
                    ["0, because gcd(0, x) = x", "1", "INT_MAX", "-1"], 0, "The out-of-range value must be the identity of the combine."),
            review("An AI wrote an iterative segment tree over 2×2 matrices for 'product of a[l..r)'. Answers are wrong on some ranges. Why?", """
                Mat query(int l, int r) {              // [l, r), combine = matrix product
                    Mat res = identity();
                    for (l += n, r += n; l < r; l >>= 1, r >>= 1) {
                        if (l & 1) res = mul(res, t[l++]);
                        if (r & 1) res = mul(res, t[--r]);
                    }
                    return res;
                }
                """, ["Line 5: right-side pieces arrive right to left; keep a separate right result as `mul(t[--r], resr)`",
                      "Line 2: the identity must be the zero matrix", "Line 3: n must be a power of two", "Nothing is wrong"], 0,
                   "Matrix product isn't commutative. Left pieces arrive in order, right pieces in reverse, so they need their own accumulator multiplied on the left."),
            review("An AI's recursive segment tree crashes on some n. What's wrong?", """
                vector<long long> t;
                void init(int n) { t.assign(2 * n, 0); }
                void build(const vector<long long>& a, int v, int lo, int hi) {
                    if (lo == hi) { t[v] = a[lo]; return; }
                    int mid = (lo + hi) / 2;
                    build(a, 2 * v, lo, mid); build(a, 2 * v + 1, mid + 1, hi);
                    t[v] = t[2 * v] + t[2 * v + 1];
                }
                """, ["Line 2: with 2v / 2v + 1 indexing nodes can exceed 2n; allocate 4n", "Line 5: mid should be (lo + hi + 1) / 2",
                      "Line 4: leaves must be stored at v + n", "Nothing is wrong"], 0,
                   "For n = 6 the deepest leaves get indices up to 12 or more. 2n is enough only for the bottom-up layout."),
            scenario("A Paytm-style ledger has 2·10⁵ daily balances, point corrections, and queries 'first day from l onward with balance ≥ x'. What's the best approach?",
                     ["Segment tree of max with a descent from l: O(log n) per query", "Binary search over prefix sums",
                      "Sort the balances once", "Rebuild a sparse table after every correction"], 0,
                     "Max isn't invertible and balances change, so a segment tree; descent avoids the O(log² n) binary search."),
            scenario("An iterative segment tree passes but is 3x slower than your friend's. Which change helps most?",
                     ["Pass nodes by const reference and avoid copying big Node structs in combine", "Switch from 2n to 8n nodes",
                      "Add endl after each answer", "Use recursion instead"], 0,
                     "Constant factors in a segment tree come from the combine; copying large structs millions of times is the usual culprit."),
            fill("Fill in the parent so the root holds the minimum (prints 1).", """
                vector<int> a{4, 1, 3, 2};
                int n = a.size();
                vector<int> t(2 * n);
                for (int i = 0; i < n; i++) t[n + i] = a[i];
                for (int i = n - 1; i > 0; i--) t[i] = min(t[2 * i], t[____]);
                cout << t[1] << "\\n";
                """, ["2 * i + 1", "2 * i - 1", "i + 1", "i / 2"], 0,
                 "Node i's children are 2i and 2i + 1.", expect="1"),
            order("Put the lines in order to build a bottom-up max tree and print the root (prints 9).", [
                "vector<int> a{4, 9, 3, 2};",
                "int n = a.size();",
                "vector<int> t(2 * n);",
                "for (int i = 0; i < n; i++) t[n + i] = a[i];",
                "for (int i = n - 1; i > 0; i--) t[i] = max(t[2 * i], t[2 * i + 1]);",
                "cout << t[1] << \"\\n\";",
            ], "Leaves first, then parents from n - 1 down to 1, so children are ready before their parent.", expect="9"),
        ],
        hook=hook(
            "A segment tree is a cricket tournament bracket: each match winner carries the answer for its half of the draw. Change one team's result and only the matches on its path to the final are replayed.",
            "Associative combine, identity for empty, 4n nodes recursive, 2n iterative.",
        ),
    ),
    topic(
        "cp-ds-lazy", "Lazy propagation and segment tree beats", "mastery", 2, 7, 35,
        covers=[
            "Range add, range assign",
            "Composing lazy tags in the right order",
            "Range chmin with segment tree beats at a glance",
            "Persistent segment trees",
            "Dynamic (sparse) segment trees",
            "Debugging lazy trees",
        ],
        brief=md("""
            - **Lazy propagation:** a range update stops at nodes fully inside the range, updates their value and leaves a **tag** meaning "my children still owe this". Range update and range query are both O(log n).
            - **push** a node's tag to its children before you recurse into them; **pull** (recompute from children) after.
            - Range add on sums: the node's sum grows by `x · length`.
            - **Assign + add:** an assign wipes any earlier add; an add after an assign changes the assigned value. Composition order matters.
            - **Segment tree beats:** `a[i] = min(a[i], x)` on a range, by storing max, second max and the count of the max.
            - **Persistent:** copy only the O(log n) nodes on the update path, keeping every old version.
            - **Dynamic:** create nodes only when touched, for index ranges like 10⁹.
            - **Trap:** using 0 as "no tag" breaks "assign 0". Keep a separate flag.
        """),
        deep=md("""
            ### The pattern
            Each node keeps its **value** (sum, min...) for its whole range and a **tag** describing an update not yet passed to its children. Three helpers:

            - `applyTag(v, len, x)`: change the node's value as if every element received the update, and merge x into its tag.
            - `push(v)`: apply the node's tag to both children, then clear it.
            - `pull(v)`: recompute the value from the children.

            ```cpp
            void applyTag(int v, int len, long long x) { sum_[v] += x * len; lz[v] += x; }
            void update(int v, int lo, int hi, int l, int r, long long x) {
                if (r < lo || hi < l) return;
                if (l <= lo && hi <= r) { applyTag(v, hi - lo + 1, x); return; }
                push(v, lo, hi);
                int mid = (lo + hi) / 2;
                update(2 * v, lo, mid, l, r, x);
                update(2 * v + 1, mid + 1, hi, l, r, x);
                sum_[v] = sum_[2 * v] + sum_[2 * v + 1];   // pull
            }
            ```

            Queries call `push` too before going down. For range min with range add, `applyTag` does `mn[v] += x` (no length).

            ### Composing tags
            With both "assign" and "add", a tag is a function `f(x)`, and a new tag g must become `g(f(x))`. Represent it as `(isSet, value)`:

            | old tag | new tag | result |
            |---|---|---|
            | anything | assign c | assign c |
            | assign c | add d | assign c + d |
            | add a | add d | add a + d |

            The general version is an affine map `x → b·x + c`: composing `(b₁, c₁)` then `(b₂, c₂)` gives `(b₂·b₁, b₂·c₁ + c₂)`, which handles "multiply range by k" plus "add to range" problems, usually modulo a prime. Getting the order backwards is the most common lazy bug.

            ### Segment tree beats at a glance
            "Set every `a[i]` in `[l, r]` to `min(a[i], x)` and report range sums" doesn't have a simple tag, because the change depends on each element. Store `max1`, `max2` (strict second max) and `cntMax` per node:

            - `x ≥ max1`: nothing changes, stop.
            - `max2 < x < max1`: only the maximums change; `sum -= (max1 - x) · cntMax`, `max1 = x`, tag it, stop.
            - otherwise recurse into both children.

            Ji Ruyi's analysis shows the total work is O((n + q) log n) for this operation alone (an extra log factor once range add is mixed in). You'll meet it in Div 1 and ICPC; recognise it from "chmin/chmax on ranges".

            ### Persistent segment trees
            When every version must stay queryable ("the array as it was after update 37"), an update creates new copies of the log n nodes on its path and shares everything else. Nodes live in pools with explicit child indices.

            ```cpp
            int newNode(int from) { L.push_back(L[from]); R.push_back(R[from]); S.push_back(S[from]); return S.size() - 1; }
            int add(int v, int lo, int hi, int pos) {          // returns the new root
                int u = newNode(v);
                S[u]++;
                if (lo < hi) {
                    int mid = (lo + hi) / 2;
                    if (pos <= mid) L[u] = add(L[v], lo, mid, pos);
                    else R[u] = add(R[v], mid + 1, hi, pos);
                }
                return u;
            }
            ```

            Classic use: k-th smallest in `a[l..r]`. Version i counts the compressed values of `a[0..i-1]`; the counts for the range are `version[r+1] - version[l]`, and you descend both trees together. Memory is O(n log n) nodes: about 4·10⁶ for n = 2·10⁵.

            ### Dynamic segment trees
            Indices up to 10⁹ online (can't compress because queries come one by one): start with a single root and create children only when an update reaches them. A point update adds at most about 31 nodes (a range update up to about four per level), so 2·10⁵ point updates need about 6·10⁶ nodes. Preallocate arrays instead of using `new` for speed.

            ### Debugging lazy trees
            1. Every recursive call into children is preceded by `push` (update **and** query).
            2. Every partial update is followed by a pull.
            3. The tag's "empty" state is the identity of composition, never a value an update can legally produce.
            4. `applyTag` uses the node's real length (`hi - lo + 1`, not `mid - lo + 1` for the right child).
            5. Stress test: compare against an O(n) brute force on random small arrays (n ≤ 8) with thousands of random operations. Lazy bugs show up in seconds this way.

            Use it when: updates and queries both cover ranges. Reach for beats, persistence or dynamic nodes only when the problem demands them.
        """),
        interview=[
            card("What problem does lazy propagation solve?",
                 "Range updates. Without it, updating `[l, r]` touches every leaf, O(n). With tags on the O(log n) nodes that cover the range, update and query are both O(log n).",
                 twists=["What exactly does a tag on a node mean for its children?"]),
            card("How do you combine 'assign' and 'add' tags?",
                 "Treat a tag as a function and compose in time order. A new assign replaces everything; an add on top of an assign shifts the assigned value; two adds sum.",
                 twists=["Write the composition for affine tags `x → b·x + c`.", "Why is `lz == 0` a bad 'no tag' test for assignments?"], trap=True),
            card("How would you keep every past version of an array and query any of them?",
                 "A persistent segment tree: each update copies only the nodes on its root-to-leaf path and returns a new root. O(log n) time and memory per update.",
                 twists=["How do you get the k-th smallest of `a[l..r]` from prefix versions?"]),
            card("Indices go up to 10⁹, updates come online. What do you do?",
                 "A dynamic segment tree that creates nodes on demand; memory is O(q log C). Offline, compressing the coordinates is simpler.",
                 twists=["Estimate the node count for 2·10⁵ updates over [0, 10⁹]."]),
            card("What is segment tree beats for?",
                 "Range chmin/chmax with range sums. Each node keeps max, strict second max and the count of max; an update stops when it changes only the maximums, which gives amortised O((n + q) log n).",
                 twists=["Why can't an ordinary lazy tag express `a[i] = min(a[i], x)`?"]),
        ],
        checks=[
            predict(_lazy("hi - mid"), ["23 10 4", "23 10 6", "26 13 10", "20 7 2"], 0,
                    "After +3 on [0, 4] and +2 on [3, 6] the array is 3 3 3 5 5 2 2."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct Tag { bool set; long long v; };     // set: value = v; else value = x + v
                Tag compose(Tag old, Tag nw) {             // nw happens after old
                    if (nw.set) return nw;
                    if (old.set) return {true, old.v + nw.v};
                    return {false, old.v + nw.v};
                }
                long long applyTo(long long x, Tag t) { return t.set ? t.v : x + t.v; }
                int main() {
                    Tag add5{false, 5}, assign2{true, 2}, add3{false, 3};
                    cout << applyTo(10, compose(compose(add5, assign2), add3)) << " "
                         << applyTo(10, compose(compose(assign2, add3), add5)) << " "
                         << applyTo(10, compose(add5, add3)) << "\\n";
                }
                """, ["5 10 18", "5 5 18", "20 10 18", "2 10 18"], 0,
                    "Add 5 then assign 2 then add 3 gives 5; assign 2, add 3, add 5 gives 10; two adds give 18."),
            fill("Fill in the right child's length in push (prints `23 10 4`).", _lazy("____"),
                 ["hi - mid", "mid - lo + 1", "hi - lo + 1", "mid - lo"], 0,
                 "The right child covers `[mid + 1, hi]`, which has `hi - mid` elements. With odd lengths, the left child's length is wrong for it.",
                 expect="23 10 4"),
            concept("A node holds an 'assign 7' tag. Then 'add 2' reaches it. What should its tag become?",
                    ["assign 9", "assign 7 then add 2 kept as two separate tags forever", "add 2", "assign 2"], 0,
                    "Every element will be 7 + 2 = 9, so the composed tag is a single assign 9."),
            concept("A persistent segment tree over n = 2·10⁵ leaves gets 2·10⁵ point updates. Roughly how many nodes exist?",
                    ["About 4·10⁵ for the base plus 18 per update: around 4·10⁶", "4·10⁵ in total", "n · q = 4·10¹⁰", "2·10⁵"], 0,
                    "Each update copies one root-to-leaf path of about log₂ n + 1 nodes."),
            concept("In segment tree beats for range chmin(x), when can an update stop at a node without recursing?",
                    ["When x ≥ max, or when second max < x < max", "Only at leaves", "When x < second max", "When the node has a tag"], 0,
                    "In those cases either nothing changes or only the maximum elements change, which the node can update by itself."),
            review("An AI's lazy tree supports 'assign range to c' and range sum. One test fails. Why?", """
                void push(int v, int lo, int hi) {
                    if (lz[v] == 0) return;                   // 0 means "no pending assign"
                    int mid = (lo + hi) / 2;
                    assignTag(2 * v, mid - lo + 1, lz[v]);
                    assignTag(2 * v + 1, hi - mid, lz[v]);
                    lz[v] = 0;
                }
                """, ["Line 2: 'assign 0' is a legal update but looks like 'no tag', so it's never pushed; use a separate flag",
                      "Line 5: the right child's length should be mid - lo + 1", "Line 6: the tag must not be cleared", "Nothing is wrong"], 0,
                   "The 'empty' state must be impossible as a real update. A bool or a sentinel outside the value range fixes it."),
            review("An AI's range-add, range-sum lazy tree gives wrong sums. What's the bug?", """
                void applyTag(int v, int lo, int hi, long long x) {
                    sum_[v] += x;
                    lz[v] += x;
                }
                """, ["Line 2: the node's sum must grow by x · (hi - lo + 1)", "Line 3: the tag must be assigned, not added",
                      "Line 2: it should be sum_[v] = x", "Nothing is wrong"], 0,
                   "Adding x to every element of a range of length len raises the sum by x · len."),
            scenario("Your lazy segment tree passes the samples and fails test 9. What's the fastest way to find the bug?",
                     ["Stress test against an O(n)-per-operation brute force on random small arrays", "Re-read the code three more times",
                      "Increase the array size to 8n", "Submit with -O3"], 0,
                     "Random small cases (n ≤ 8, thousands of operations) find lazy bugs quickly and give a tiny failing input to trace."),
            scenario("Queries ask for the k-th smallest value in a[l..r] on a static array of 2·10⁵, answered online. Which structure fits?",
                     ["A persistent segment tree over prefix versions of compressed values", "A sparse table",
                      "A Fenwick tree of the raw values", "Sorting a[l..r] per query"], 0,
                     "Subtracting version l from version r + 1 gives counts for exactly that range, and a joint descent finds the k-th in O(log n)."),
            order("Put the steps of a lazy range update in order (prints them).", [
                "vector<string> s;",
                "s.push_back(\"return if disjoint\");",
                "s.push_back(\"tag if fully covered\");",
                "s.push_back(\"push to children\");",
                "s.push_back(\"recurse left and right\");",
                "s.push_back(\"pull from children\");",
                "for (size_t i = 0; i < s.size(); i++) cout << s[i] << (i + 1 < s.size() ? \", \" : \"\\n\");",
            ], "Handle the two easy cases, push before going down, pull after coming back.",
                expect="return if disjoint, tag if fully covered, push to children, recurse left and right, pull from children"),
        ],
        hook=hook(
            "Lazy tags are a class monitor's notebook: the teacher says 'everyone in rows 1-5 gets 2 bonus marks', the monitor writes it once on the row group, and passes it down to individual students only when someone actually asks for a single mark.",
            "Push before you go down, pull when you come back, and compose tags in time order.",
        ),
    ),
    topic(
        "cp-ds-dsu", "Disjoint set union in depth", "interview", 3, 5, 26,
        covers=[
            "Path compression and union by size",
            "DSU with extra data (sizes, sums, parity)",
            "DSU with rollback",
            "Offline connectivity tricks (reverse deletions, divide and conquer over time)",
            "DSU on edges sorted by weight (Kruskal, threshold queries)",
            "Small-to-large merging",
        ],
        brief=md("""
            - **DSU** (union-find) keeps a partition into sets: `find(x)` returns the set's root, `unite(a, b)` merges two sets.
            - With **path compression** and **union by size**, each operation is amortised O(α(n)), effectively constant.
            - Store extras at the root: size, sum, min, edge count. **Parity DSU** stores each node's parity relative to its parent; it checks bipartiteness or "same/different" constraints online.
            - **Rollback:** union by size **without** path compression, and a stack of changes to undo. find is O(log n).
            - Deletions are hard; offline, **reverse time** so deletions become insertions.
            - **Kruskal:** sort edges by weight and unite; queries "connected using edges ≤ w" are answered offline in sorted order.
            - **Small-to-large:** always merge the smaller container into the larger; each element moves O(log n) times.
            - **Trap:** `p[b] = a` on raw a, b instead of on their roots.
        """),
        deep=md("""
            ### The standard structure
            ```cpp
            struct DSU {
                vector<int> p, sz;
                DSU(int n) : p(n), sz(n, 1) { iota(p.begin(), p.end(), 0); }
                int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                bool unite(int a, int b) {
                    a = find(a), b = find(b);
                    if (a == b) return false;
                    if (sz[a] < sz[b]) swap(a, b);
                    p[b] = a, sz[a] += sz[b];
                    return true;
                }
            };
            ```

            Union by size keeps trees O(log n) deep; path compression flattens them as you search. Together the amortised cost is the inverse Ackermann function α(n), at most 4 for any real input. Either one alone gives O(log n). The recursive `find` can hit deep recursion only before compression, and with union by size depth stays below 20 for 10⁶ nodes. An iterative alternative is **path halving**: `while (p[x] != x) x = p[x] = p[p[x]];`.

            Returning `bool` from `unite` is handy: it tells you whether an edge joined two components (Kruskal) or closed a cycle.

            ### Extra data per set
            Keep the data at the root and merge it in `unite`: `sum[a] += sum[b]`, `mn[a] = min(mn[a], mn[b])`, `edges[a] += edges[b] + 1`. "Is this component a tree?" is `edges == size - 1`.

            **Parity (or weighted) DSU:** each node stores `d[x]`, its relation to its parent: parity for "same/different team" or a distance for "x is 3 more than y". `find` accumulates it while compressing:

            ```cpp
            pair<int, int> find(int x) {                // root, parity of x relative to root
                if (p[x] == x) return {x, 0};
                auto [r, d] = find(p[x]);
                par[x] ^= d;
                p[x] = r;
                return {r, par[x]};
            }
            ```

            Adding "a and b are on different teams" with roots ra, rb sets `par[rb] = pa ^ pb ^ 1`. If they already share a root, the constraint is consistent only if `pa != pb`. That's an online bipartiteness check: an IPL-auction style "these two must be in different squads" stream, rejecting the first contradiction.

            ### Rollback
            Some offline algorithms need to undo the last unions. Drop path compression (it changes many pointers), keep union by size so find stays O(log n), and push every change onto a stack:

            ```cpp
            bool unite(int a, int b) {
                a = find(a), b = find(b);
                if (a == b) { hist.push_back({-1, -1}); return false; }
                if (sz[a] < sz[b]) swap(a, b);
                hist.push_back({b, a});
                p[b] = a, sz[a] += sz[b], comps--;
                return true;
            }
            void rollback() {
                auto [b, a] = hist.back(); hist.pop_back();
                if (b == -1) return;
                p[b] = b, sz[a] -= sz[b], comps++;
            }
            ```

            ### Offline connectivity
            - **Only deletions:** read all of them, start from the final graph, and process in reverse, so each deletion becomes a union. Answers come out reversed.
            - **Insertions and deletions mixed:** each edge is alive during some time intervals. Put each interval on the O(log q) nodes of a segment tree over time, then DFS the tree: unite on entry, answer queries at leaves, roll back on exit. O(q log q log n) total.

            ### Edges sorted by weight
            Kruskal's MST: sort edges, unite when the endpoints differ. The same sweep answers threshold queries offline: sort queries "are u and v connected using only edges with weight ≤ w?" by w, add edges up to w, then call find. For "the minimum possible maximum edge on a path from u to v", the answer is the weight of the edge whose union first connects them, and it's the same along the MST. Building a **Kruskal reconstruction tree** (each union creates a new node holding the weight) turns these into LCA queries.

            ### Small-to-large merging
            Merging two sets or maps costs the size of the smaller one if you always insert the smaller into the larger (`if (a.size() < b.size()) swap(a, b);`, which is O(1) for STL containers). An element moves only when its container at least doubles, so it moves at most log₂ n times: O(n log n) inserts overall, times the container's own cost. It's how you merge colour counts up a tree ("number of distinct colours in each subtree") and how union by size gets its bound.

            Use it when: the problem talks about components, groups, merging, or "same/different" constraints, and things only join (or you can make them only join offline).
        """),
        interview=[
            card("What's the time complexity of DSU with path compression and union by size?",
                 "Amortised O(α(n)) per operation, where α is the inverse Ackermann function, at most 4 in practice. Either optimisation alone gives O(log n).",
                 twists=["What happens to the depth with neither optimisation? Give an input.", "Which of the two can't you use with rollback, and why?"]),
            card("How do you check bipartiteness while edges arrive one at a time?",
                 "Parity DSU: each node stores its parity relative to its parent. An edge between two nodes in the same set is fine only if their parities differ; otherwise an odd cycle exists.",
                 twists=["Extend it to constraints like 'x - y = 5'."]),
            card("Edges are deleted one by one; after each deletion, report the number of components. How?",
                 "Offline in reverse: start from the graph with all deletions applied, add edges back in reverse order with DSU, record counts, then output them reversed.",
                 twists=["Now insertions and deletions are mixed. What changes?"], trap=True),
            card("For many queries 'can you get from u to v using roads with toll ≤ w', what's an efficient approach?",
                 "Sort the queries by w and the edges by weight, add edges with weight ≤ w to a DSU, and answer each query with two finds. O((m + q) log) for the sorts.",
                 twists=["Answer them online instead. What structure would you build?"]),
            card("Why is small-to-large merging O(n log n)?",
                 "An element is moved only when its set is the smaller one, so the merged set is at least twice as big. A set can double only log₂ n times, so each element moves at most log n times.",
                 twists=["What's the total cost if the containers are std::set?"]),
        ],
        checks=[
            predict(_DSU + md("""
                int main() {
                    DSU d(6);
                    int comps = 6;
                    comps -= d.unite(0, 1);
                    comps -= d.unite(1, 2);
                    comps -= d.unite(3, 4);
                    bool again = d.unite(2, 0);
                    cout << comps << " " << d.sz[d.find(2)] << " " << again << "\\n";
                }
                """), ["3 3 0", "2 3 1", "3 2 0", "4 3 0"], 0,
                    "{0, 1, 2}, {3, 4} and {5}; uniting 2 and 0 again returns false because they share a root."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                vector<int> p, par;
                pair<int, int> find(int x) {
                    if (p[x] == x) return {x, 0};
                    auto [r, d] = find(p[x]);
                    par[x] ^= d;
                    p[x] = r;
                    return {r, par[x]};
                }
                bool differ(int a, int b) {
                    auto [ra, pa] = find(a);
                    auto [rb, pb] = find(b);
                    if (ra == rb) return pa != pb;
                    p[rb] = ra;
                    par[rb] = pa ^ pb ^ 1;
                    return true;
                }
                int main() {
                    p.resize(7); par.assign(7, 0);
                    iota(p.begin(), p.end(), 0);
                    bool a = differ(0, 1) & differ(1, 2) & differ(2, 0);
                    bool b = differ(3, 4) & differ(4, 5) & differ(5, 6) & differ(6, 3);
                    cout << (a ? "yes" : "no") << " " << (b ? "yes" : "no") << "\\n";
                }
                """, ["no yes", "yes yes", "no no", "yes no"], 0,
                    "A triangle is an odd cycle, so not bipartite; a 4-cycle is bipartite."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                struct RollbackDSU {
                    vector<int> p, sz;
                    vector<pair<int, int>> hist;
                    int comps;
                    RollbackDSU(int n) : p(n), sz(n, 1), comps(n) { iota(p.begin(), p.end(), 0); }
                    int find(int x) { while (p[x] != x) x = p[x]; return x; }
                    bool unite(int a, int b) {
                        a = find(a), b = find(b);
                        if (a == b) { hist.push_back({-1, -1}); return false; }
                        if (sz[a] < sz[b]) swap(a, b);
                        hist.push_back({b, a});
                        p[b] = a, sz[a] += sz[b], comps--;
                        return true;
                    }
                    void rollback() {
                        auto [b, a] = hist.back(); hist.pop_back();
                        if (b == -1) return;
                        p[b] = b, sz[a] -= sz[b], comps++;
                    }
                };
                int main() {
                    RollbackDSU d(5);
                    d.unite(0, 1); d.unite(2, 3);
                    cout << d.comps << " ";
                    size_t snap = d.hist.size();
                    d.unite(1, 2); d.unite(3, 0);
                    cout << d.comps << " ";
                    while (d.hist.size() > snap) d.rollback();
                    cout << d.comps << " " << (d.find(0) == d.find(2)) << "\\n";
                }
                """, ["3 2 3 0", "3 2 2 1", "3 1 3 0", "3 2 3 1"], 0,
                    "The failed union still records a marker, so rolling back to the snapshot undoes both calls and 0 and 2 separate again."),
            predict(_DSU + md("""
                int main() {
                    vector<array<int, 3>> e{{4, 0, 1}, {1, 0, 2}, {2, 1, 2}, {5, 1, 3}, {8, 2, 3}, {3, 3, 4}, {9, 2, 4}};
                    sort(e.begin(), e.end());
                    DSU d(5);
                    long long total = 0;
                    int used = 0;
                    for (auto [w, u, v] : e) if (d.unite(u, v)) total += w, used++;
                    cout << total << " " << used << "\\n";
                }
                """), ["11", "11 4", "15 4", "10 4"], 1,
                    "Kruskal takes 1, 2 and 3, skips 4 (it would close a cycle with 0-2-1), then takes 5: 11 with n - 1 = 4 edges."),
            predict(_DSU + md("""
                int main() {
                    vector<array<int, 3>> e{{4, 0, 1}, {1, 0, 2}, {2, 1, 2}, {5, 1, 3}, {3, 3, 4}};
                    vector<array<int, 4>> q{{4, 0, 3, 0}, {5, 0, 4, 1}, {2, 1, 2, 2}};   // {w, u, v, index}
                    sort(e.begin(), e.end());
                    sort(q.begin(), q.end());
                    DSU d(5);
                    vector<int> ans(q.size());
                    size_t j = 0;
                    for (auto [w, u, v, idx] : q) {
                        while (j < e.size() && e[j][0] <= w) d.unite(e[j][1], e[j][2]), j++;
                        ans[idx] = d.find(u) == d.find(v);
                    }
                    for (int x : ans) cout << x << " ";
                    cout << "\\n";
                }
                """), ["0 1 1", "1 1 1", "0 0 1", "0 1 0"], 0,
                    "With edges ≤ 4, node 3 joins only 4, so 0 and 3 are apart; the weight-5 edge links 1 and 3; 1 and 2 are joined by the weight-2 edge."),
            review("An AI wrote this union. Components come out wrong after a few merges. Why?", """
                int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                void unite(int a, int b) {
                    if (find(a) != find(b)) {
                        p[b] = a;
                        sz[a] += sz[b];
                    }
                }
                """, ["Line 4: it links the raw nodes, not their roots; b's old root keeps its own parent and sizes go wrong",
                      "Line 1: path compression is incorrect", "Line 3: it should compare a and b directly", "Nothing is wrong"], 0,
                   "If b isn't a root, `p[b] = a` cuts b out of its tree and leaves the rest of its set behind. Link `find(b)` under `find(a)`."),
            review("An AI added path compression to a DSU with rollback. Offline answers become wrong. Why?", """
                int find(int x) { return p[x] == x ? x : p[x] = find(p[x]); }
                void rollback() {
                    auto [b, a] = hist.back(); hist.pop_back();
                    p[b] = b;
                    sz[a] -= sz[b];
                }
                """, ["Line 1: compression re-points nodes of b's tree straight at a, and rollback restores only p[b]",
                      "Line 4: should be p[b] = a", "Line 5: sizes don't need restoring", "Nothing is wrong"], 0,
                   "Rollback must undo every pointer change. Use union by size alone, which keeps find at O(log n)."),
            concept("Which statement about DSU is true?",
                    ["Path compression plus union by size gives amortised O(α(n)) per operation",
                     "DSU supports deleting an edge in O(1)", "Union by size alone makes find O(1)", "Path compression alone is O(α(n))"], 0,
                    "Deletion isn't supported; each optimisation alone gives O(log n) amortised; both together give α(n)."),
            concept("You merge std::set colour lists up a tree, always inserting the smaller set into the larger. Total cost for n nodes?",
                    ["O(n log² n)", "O(n²)", "O(n)", "O(n log n log log n) only with hashing"], 0,
                    "Each element moves O(log n) times and each insert into a std::set costs O(log n)."),
            scenario("A friend network on a college app only ever adds friendships, and the app asks 'are A and B in the same friend group?' 10⁶ times. What do you use?",
                     ["A DSU: unite on each friendship, compare roots on each query", "BFS from A on every query",
                      "Floyd-Warshall once", "A segment tree over user ids"], 0,
                     "Only merges, never splits: exactly what union-find is built for."),
            fill("Fill in find so it returns the root and compresses the path (prints 1).", """
                vector<int> p(4);
                iota(p.begin(), p.end(), 0);
                function<int(int)> find = [&](int x) { return p[x] == x ? x : p[x] = ____; };
                auto unite = [&](int a, int b) { a = find(a), b = find(b); if (a != b) p[b] = a; };
                unite(2, 3); unite(1, 2); unite(0, 1);
                cout << (find(3) == find(1)) << "\\n";
                """, ["find(p[x])", "p[x]", "x", "p[p[x]]"], 0,
                 "find must recurse to the root and store it; one step up (`p[x]`) only reaches the parent.", expect="1"),
            order("Put the lines in order: path halving from node 4 (prints `0 2`).", [
                "vector<int> p{0, 0, 1, 2, 3}; int x = 4;",
                "while (p[x] != x) {",
                "    p[x] = p[p[x]];",
                "    x = p[x];",
                "}",
                "cout << x << \" \" << p[4] << \"\\n\";",
            ], "Each step points x at its grandparent, then moves there: the path shrinks by half as you walk.", expect="0 2"),
        ],
        hook=hook(
            "DSU is a WhatsApp group merge: when two family groups combine, nobody messages everyone; each person just knows who their group admin is, and asking 'who's your admin's admin' a few times always reaches the one real admin.",
            "Unite roots, by size; compress paths; reverse time when you must delete.",
        ),
    ),
    topic(
        "cp-ds-ordered", "Ordered sets, multisets and policy-based structures", "interview", 3, 5, 24,
        covers=[
            "std::set and multiset for order statistics by iteration",
            "Erasing one copy from a multiset",
            "__gnu_pbds ordered_set with find_by_order and order_of_key",
            "Map of intervals",
            "Priority queues with deletion",
            "Custom comparators",
        ],
        brief=md("""
            - `set`, `multiset` and `map` are balanced trees: insert, erase, `find`, `lower_bound`, `upper_bound` in O(log n), plus `begin()` (min) and `prev(end())` (max).
            - They have **no rank query**: `distance(s.begin(), it)` is O(n). Use the member `s.lower_bound(x)`, never `std::lower_bound(s.begin(), s.end(), x)`, which is O(n) on tree iterators.
            - `ms.erase(x)` removes **every** copy; `ms.erase(ms.find(x))` removes one (check `find` isn't `end()`).
            - GCC's **pbds** `ordered_set` adds `find_by_order(k)` (k-th, 0-based) and `order_of_key(x)` (count of elements < x) in O(log n). For duplicates, store `pair<value, uniqueId>`.
            - A **map of intervals** (`start → value`) handles "assign colour to [l, r)" by splitting at l and r.
            - `priority_queue` can't erase: use a multiset, or a second heap of deleted values (**lazy deletion**).
            - **Trap:** a comparator that calls two different elements "equal" makes the set drop one of them.
        """),
        deep=md("""
            ### What the tree containers give you
            ```cpp
            set<int> s{10, 20, 30, 40};
            auto it = s.lower_bound(25);   // first ≥ 25: 30
            auto jt = s.upper_bound(30);   // first > 30: 40
            int mx = *s.rbegin();          // 40
            ```

            Everything is O(log n), and iteration is in sorted order. To get "the k-th smallest" you walk k steps: O(k). To get "how many are below x" you'd need `distance`, which is O(n) on a tree. That's the gap pbds fills.

            ### multiset: one copy or all
            ```cpp
            multiset<int> ms{5, 3, 5, 5, 1};
            ms.erase(ms.find(5));   // one 5 gone, two left
            ms.erase(5);            // all remaining 5s gone
            ```

            Calling `erase(find(x))` when x is absent passes `end()`, which is undefined behaviour. In contest problems like "maintain the current prices of all open orders and report the maximum", a multiset with `erase(find(price))` is the clean tool. `ms.count(x)` costs O(log n + count), so avoid it as an existence test on heavy duplicates; use `find`.

            ### Policy-based ordered_set
            ```cpp
            #include <ext/pb_ds/assoc_container.hpp>
            #include <ext/pb_ds/tree_policy.hpp>
            using namespace __gnu_pbds;
            template <class T>
            using ordered_set = tree<T, null_type, less<T>, rb_tree_tag, tree_order_statistics_node_update>;

            ordered_set<int> os;
            os.insert(30); os.insert(10); os.insert(20);
            *os.find_by_order(1);      // 20 (0-based k-th)
            os.order_of_key(25);       // 2 elements are < 25
            ```

            It's GCC-only, which every major judge uses. It behaves like a `set` (no duplicates). For a multiset, insert `{value, timestamp}` pairs and query `order_of_key({x, INT_MIN})` for "count < x". The `less_equal` hack is popular but breaks `find`, `erase` by value and swaps the meaning of `lower_bound`/`upper_bound`, so avoid it.

            Typical uses: "for each new exam result, print its rank among all results so far", inversion-style counting online, the k-th smallest in a sliding window.

            ### Map of intervals
            When updates assign a value to a whole range and the number of distinct pieces stays small, store only where each piece starts:

            ```cpp
            map<int, int> m{{0, 0}, {n, -1}};          // start → value; n is a sentinel
            auto split = [&](int pos) {                // make pos the start of a piece
                auto it = m.lower_bound(pos);
                if (it->first == pos) return it;
                --it;
                return m.emplace(pos, it->second).first;
            };
            auto assign = [&](int l, int r, int v) {   // [l, r)
                auto itr = split(r), itl = split(l);
                m.erase(itl, itr);
                m[l] = v;
            };
            ```

            Each assign adds at most two pieces and erases the ones it covers, so total work is O((n + q) log n) amortised. It's how you track "booked seat ranges on a train" or "which colour each fence segment is". With random assignments (the "Chtholly tree" problems) even non-assign queries that iterate over pieces stay fast in expectation; with adversarial input they don't.

            ### Deleting from a heap
            `priority_queue` only exposes the top. Two options:

            - Use a `multiset` and `prev(ms.end())` as the max. Simple, a bit slower.
            - **Lazy deletion:** keep a second structure of deleted values; before reading the top, pop while the top is marked deleted (and unmark it). Each value is popped once, so it stays O(log n) amortised. Dijkstra's "skip stale entries" check is the same idea.

            ### Custom comparators
            A comparator must be a **strict weak ordering**: `cmp(a, a)` is false, and if neither `cmp(a, b)` nor `cmp(b, a)` holds, the container treats a and b as the **same key**.

            ```cpp
            auto byLen = [](const string& a, const string& b) { return a.size() < b.size(); };
            set<string, decltype(byLen)> s(byLen);    // "neft" and "imps" collide: same length
            ```

            Fix it by breaking ties: `return a.size() != b.size() ? a.size() < b.size() : a < b;`. Using `<=` breaks the rules outright and can corrupt the tree or crash `sort`.

            Use it when: you need sorted order, nearest neighbours, or ranks while elements come and go.
        """),
        interview=[
            card("How do you remove just one occurrence of x from a std::multiset?",
                 "`auto it = ms.find(x); if (it != ms.end()) ms.erase(it);`. `ms.erase(x)` removes all copies.",
                 twists=["What happens with `ms.erase(ms.find(x))` when x isn't there?"], trap=True),
            card("How do you find the rank of x in a dynamic set in O(log n)?",
                 "std::set can't do it in O(log n). Use GCC's pbds ordered_set (`order_of_key`), a Fenwick tree over compressed values, or a treap with subtree sizes.",
                 twists=["Why is `distance(s.begin(), s.find(x))` O(n)?", "How do you allow duplicates in a pbds ordered_set?"]),
            card("Why is `std::lower_bound(s.begin(), s.end(), x)` slow on a std::set?",
                 "set iterators are bidirectional, so the generic binary search must step through elements one at a time to reach midpoints: O(n). The member `s.lower_bound(x)` walks the tree in O(log n).",
                 twists=["Does the same problem happen with a sorted vector?"]),
            card("How do you support 'delete arbitrary element' on a priority queue?",
                 "Either use a multiset, or keep a 'to delete' heap/multiset and discard tops that are marked deleted before reading the real top (lazy deletion).",
                 twists=["Where does Dijkstra use this idea?"]),
            card("What's wrong with a set comparator that only compares one field?",
                 "Elements that tie on that field look equal, so the set keeps just one of them. Break ties on another field, or use a multiset if ties really are duplicates.",
                 twists=["What can go wrong if the comparator uses `<=`?"]),
        ],
        checks=[
            predict("""
                multiset<int> ms{5, 3, 5, 5, 1};
                ms.erase(ms.find(5));
                cout << ms.count(5) << " ";
                ms.erase(5);
                cout << ms.size() << "\\n";
                """, ["2 2", "2 4", "0 2", "1 3"], 0,
                    "`erase(find(5))` removes one copy; `erase(5)` then removes both remaining copies, leaving {1, 3}."),
            predict(_PBDS + md("""
                int main() {
                    ordered_set<int> s;
                    for (int x : {40, 10, 30, 20}) s.insert(x);
                    cout << *s.find_by_order(2) << " " << s.order_of_key(25) << " " << s.order_of_key(10) << " "
                         << (s.find_by_order(4) == s.end()) << "\\n";
                }
                """), ["30 2 0 1", "20 2 0 1", "30 3 1 1", "30 2 0 0"], 0,
                    "find_by_order is 0-based (index 2 is 30); order_of_key counts elements strictly less than the key; index 4 is past the end."),
            predict(_PBDS + md("""
                int main() {
                    ordered_set<pair<int, int>> s;
                    vector<int> v{5, 5, 3, 7};
                    for (int i = 0; i < 4; i++) s.insert({v[i], i});
                    cout << s.order_of_key({5, INT_MIN}) << " " << s.order_of_key({6, INT_MIN}) << " ";
                    s.erase(s.lower_bound({5, INT_MIN}));
                    cout << s.size() << " " << s.find_by_order(1)->first << "\\n";
                }
                """), ["1 3 3 5", "1 3 2 5", "2 3 3 5", "1 2 3 7"], 0,
                    "Pairs with distinct ids act as a multiset. One element is below 5, three below 6; erasing the first 5 leaves {3, 5, 7}."),
            predict("""
                auto byLen = [](const string& a, const string& b) { return a.size() < b.size(); };
                set<string, decltype(byLen)> s(byLen);
                for (string x : {"upi", "neft", "imps", "rtgs"}) s.insert(x);
                cout << s.size() << " " << *s.rbegin() << "\\n";
                """, ["2 neft", "4 rtgs", "2 rtgs", "3 neft"], 0,
                    "The set treats strings of equal length as the same key, so only the first 4-letter one, \"neft\", stays."),
            predict("""
                map<int, int> m{{0, 0}, {10, -1}};
                auto split = [&](int pos) {
                    auto it = m.lower_bound(pos);
                    if (it->first == pos) return it;
                    --it;
                    return m.emplace(pos, it->second).first;
                };
                auto assign = [&](int l, int r, int v) {
                    auto itr = split(r), itl = split(l);
                    m.erase(itl, itr);
                    m[l] = v;
                };
                assign(2, 6, 1);
                assign(4, 8, 2);
                for (auto [s, c] : m) if (c != -1) cout << s << ":" << c << " ";
                cout << "\\n";
                """, ["0:0 2:1 4:2 8:0", "0:0 2:1 6:2 8:0", "0:0 2:1 4:2", "2:1 4:2 8:0"], 0,
                    "After both assigns, [0, 2) is 0, [2, 4) is 1, [4, 8) is 2 and [8, 10) is back to 0."),
            concept("How long does `std::lower_bound(s.begin(), s.end(), x)` take on a std::set of n elements?",
                    ["O(n): set iterators can't jump, so it steps through elements", "O(log n)", "O(1)", "It doesn't compile"], 0,
                    "It compiles and is correct, but slow. Use the member `s.lower_bound(x)`."),
            concept("Why avoid `tree<int, null_type, less_equal<int>, ...>` as a pbds multiset?",
                    ["find and erase by value stop working, and lower_bound/upper_bound swap meanings", "It doesn't compile",
                     "It makes find_by_order O(n)", "It uses twice the memory"], 0,
                    "less_equal isn't a strict weak ordering. Store pairs with a unique id instead."),
            review("An AI tracks open sell orders and must cancel one order at a price. Some cancels wipe out other orders. Why?", """
                multiset<long long> asks;
                void place(long long price) { asks.insert(price); }
                void cancel(long long price) { asks.erase(price); }
                long long bestAsk() { return *asks.begin(); }
                """, ["Line 3: erase(price) removes every order at that price; erase(asks.find(price)) removes one",
                      "Line 4: the best ask is *asks.rbegin()", "Line 1: should be a set", "Nothing is wrong"], 0,
                   "Erase by value removes all equal keys. Erase by iterator removes exactly one."),
            review("An AI keeps the max of active scores with a heap and a 'deleted' multiset. After deleting and re-adding the same score, the max is wrong. Why?", """
                priority_queue<int> pq;
                multiset<int> gone;
                void add(int x) { pq.push(x); }
                void del(int x) { gone.insert(x); }
                int top() {
                    while (gone.count(pq.top())) pq.pop();
                    return pq.top();
                }
                """, ["Line 6: it never removes the mark from `gone`, so a later copy of the same score is also discarded",
                      "Line 4: deletion must pop the heap immediately", "Line 1: needs a min-heap", "Nothing is wrong"], 0,
                   "Each mark must cancel exactly one heap entry: `gone.erase(gone.find(pq.top()))` before popping."),
            scenario("An exam portal receives 2·10⁵ results one at a time and must print each new result's rank among those so far. Which tool is simplest in C++?",
                     ["A pbds ordered_set of {score, id} pairs with order_of_key", "A std::set and distance()",
                      "Sort all scores after every insert", "An unordered_map"], 0,
                     "order_of_key is O(log n); distance on a set iterator is O(n)."),
            fill("Fill in so exactly one copy of 5 is removed (prints `2 4`).", """
                multiset<int> ms{5, 3, 5, 5, 1};
                ms.erase(____);
                cout << ms.count(5) << " " << ms.size() << "\\n";
                """, ["ms.find(5)", "5", "ms.begin()", "ms.lower_bound(6)"], 0,
                 "Erasing by iterator removes one element; erasing by value removes every copy.", expect="2 4"),
            order("Put the lines in order: a max-heap with lazy deletion of 9 (prints 7).", [
                "priority_queue<int> pq; multiset<int> gone{9};",
                "for (int x : {7, 3, 9, 5}) pq.push(x);",
                "while (!pq.empty() && gone.count(pq.top())) {",
                "    gone.erase(gone.find(pq.top()));",
                "    pq.pop();",
                "}",
                "cout << pq.top() << \"\\n\";",
            ], "Clear the mark while the deleted value is still on top, then pop it.", expect="7"),
        ],
        hook=hook(
            "A multiset is the queue of numbered tokens at a bank counter: tokens stay sorted, you can see the smallest and largest at once, and cancelling one token must not throw away everyone else holding the same number.",
            "erase(find(x)) for one copy; pbds for ranks; break comparator ties.",
        ),
    ),
    topic(
        "cp-ds-sqrt", "Square-root decomposition and Mo's algorithm", "mastery", 2, 6, 30,
        covers=[
            "Blocks of size √n",
            "Mo's ordering for offline range queries",
            "Add/remove operations",
            "Mo's with updates at a glance",
            "Sqrt tricks on queries (rebuild every √q updates, heavy/light split)",
            "Choosing the block size",
        ],
        brief=md("""
            - **Sqrt decomposition:** cut the array into blocks of about √n and keep a summary per block. A query uses ≤ 2 partial blocks plus whole-block summaries: O(√n). A point update fixes one summary: O(1) or O(√n).
            - **Mo's algorithm:** answer offline range queries by sorting them by `(l / B, r)` and moving two pointers, applying `add(i)` and `remove(i)` one index at a time.
            - Total pointer moves are about O((n + q)√n) with B = √n; B = n / √q gives O(n√q).
            - Moving order: **expand first, then shrink**, so the window never becomes "negative".
            - **Mo's with updates:** add a time pointer, use B ≈ n^(2/3), O(n^(5/3)).
            - **Sqrt on queries:** buffer updates and rebuild every √q of them; or treat values that occur more than √n times ("heavy") separately.
            - **Trap:** sorting queries by `(l, r)` instead of `(l / B, r)` makes the right pointer swing back and forth: O(n·q).
        """),
        deep=md("""
            ### Blocks
            With block size B, element i is in block `i / B`. Keep `blk[b]` = sum (or min, or a sorted copy, or a count table) of that block.

            ```cpp
            long long query(int l, int r) {             // inclusive
                long long s = 0;
                while (l <= r && l % B != 0) s += a[l++];         // left partial block
                while (l + B - 1 <= r) s += blk[l / B], l += B;   // whole blocks
                while (l <= r) s += a[l++];                       // right partial block
                return s;
            }
            void update(int i, long long v) { blk[i / B] += v - a[i]; a[i] = v; }
            ```

            For sums a Fenwick tree is better, but blocks shine when the per-block summary is something a segment tree can't merge cheaply: "count of elements ≤ x in [l, r]" (keep each block sorted and binary search it), "add to a range and count values equal to k", or "rotate / move elements". A query costs O(n/B + B), minimised at B = √n.

            ### Mo's algorithm
            For offline queries where you can maintain the answer while adding or removing one element at either end: distinct counts, frequency of the most common value under some rule, "number of pairs with equal values".

            ```cpp
            sort(q.begin(), q.end(), [&](auto& x, auto& y) {
                if (x.l / B != y.l / B) return x.l / B < y.l / B;
                return (x.l / B) & 1 ? x.r > y.r : x.r < y.r;     // odd-even trick
            });
            int curL = 0, curR = -1;                               // empty window
            for (auto& [l, r, idx] : q) {
                while (curL > l) add(--curL);
                while (curR < r) add(++curR);
                while (curL < l) remove(curL++);
                while (curR > r) remove(curR--);
                ans[idx] = current;
            }
            ```

            Why it's fast: within one block of l values, r only increases, so the right pointer moves O(n) per block, O(n · n/B) overall. The left pointer moves at most B per query, O(q · B). With B = √n and q ≈ n that's O(n√n): 2·10⁵ gives about 9·10⁷ moves, fine in 2 seconds if `add`/`remove` are O(1) with arrays, not maps. The odd-even trick (reverse r in odd blocks) saves the right pointer's return trip and often cuts time by a third; sorting by a **Hilbert curve** order is faster still.

            Expanding before shrinking matters: shrinking first can call `remove` on an element that was never added, pushing counts below zero and breaking "became zero" checks.

            ### Mo's with updates at a glance
            If point updates are mixed in, give each query a timestamp t (number of updates before it). Sort by `(l / B, r / B, t)` with B ≈ n^(2/3) and move three pointers; moving time applies or undoes an update, and if the updated position is inside the window, remove the old value and add the new one. Complexity O(n^(5/3)), about 2·10⁸ for n = 10⁵: possible, but tight.

            ### Sqrt tricks on queries
            - **Rebuild periodically:** keep a static structure (prefix sums, a sorted array) plus a buffer of recent updates. Each query asks the static structure and scans the buffer, O(√q); every √q updates, rebuild in O(n). Total O((n + q)√q).
            - **Heavy/light:** values (or vertices) appearing more than √n times are "heavy"; there are at most √n of them, so precompute something for each heavy one, and handle light ones by brute force since each is small. The classic is counting triangles or answering "distance between two values' occurrences".

            ### Choosing B
            | method | B | cost |
            |---|---|---|
            | blocks over the array | √n | O(√n) per query |
            | Mo's | n / √q | O(n√q) total |
            | Mo's with updates | n^(2/3) | O(n^(5/3)) total |

            Constants matter more than theory here. Try B a little above √n (say 1.5√n) when updates are cheap; make arrays global and avoid `map` in `add`/`remove`.

            Use it when: queries are offline and the answer changes by O(1) per added or removed element, or when no clean tree structure exists.
        """),
        interview=[
            card("What's the complexity of Mo's algorithm, and why?",
                 "With block size B and queries sorted by (l / B, r): the right pointer moves O(n) per block, O(n²/B) total; the left pointer moves O(B) per query. B = n/√q gives O(n√q) pointer moves, each costing one add or remove.",
                 twists=["Why must the queries be known in advance?", "What changes if add/remove cost O(log n)?"]),
            card("What do add and remove need to support for Mo's to work?",
                 "Updating the maintained answer when one element enters or leaves the window, ideally in O(1). Distinct counts work: track a frequency array and a counter of non-zero entries.",
                 twists=["Why is 'range minimum' awkward for Mo's?"], trap=True),
            card("When would you use sqrt decomposition instead of a segment tree?",
                 "When the block summary can't be merged cheaply but can be rebuilt or searched quickly: counting elements ≤ x in a range (sorted blocks), complex range operations, or when a simple O(√n) solution fits the limits and is far less code.",
                 twists=["Count elements ≤ x in [l, r] with updates: what does each block store?"]),
            card("Give the idea behind heavy/light splitting.",
                 "Items with frequency above a threshold T are heavy; there are at most n/T of them, so each can get an O(n) precomputation. Light items are small, so brute force on them is cheap. T = √n balances the two.",
                 twists=["How does it apply to counting triangles in a graph?"]),
        ],
        checks=[
            predict("""
                vector<long long> a{1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
                int n = a.size(), B = 3;
                vector<long long> blk((n + B - 1) / B, 0);
                for (int i = 0; i < n; i++) blk[i / B] += a[i];
                auto query = [&](int l, int r) {
                    long long s = 0;
                    while (l <= r && l % B != 0) s += a[l++];
                    while (l + B - 1 <= r) s += blk[l / B], l += B;
                    while (l <= r) s += a[l++];
                    return s;
                };
                auto update = [&](int i, long long v) { blk[i / B] += v - a[i]; a[i] = v; };
                cout << query(2, 8) << " ";
                update(5, 0);
                cout << query(2, 8) << "\\n";
                """, ["42 36", "42 42", "35 29", "42 30"], 0,
                    "3 + 4 + ... + 9 = 42; setting a[5] (the value 6) to 0 lowers it by 6."),
            predict("""
                int B = 3;
                vector<array<int, 3>> q{{0, 5, 0}, {1, 2, 1}, {6, 8, 2}, {2, 9, 3}, {7, 7, 4}, {4, 6, 5}, {3, 8, 6}};
                sort(q.begin(), q.end(), [&](const array<int, 3>& x, const array<int, 3>& y) {
                    int bx = x[0] / B, by = y[0] / B;
                    if (bx != by) return bx < by;
                    return (bx & 1) ? x[1] > y[1] : x[1] < y[1];
                });
                for (auto& e : q) cout << e[2] << " ";
                cout << "\\n";
                """, ["1 0 3 6 5 4 2", "1 0 3 5 6 4 2", "0 1 3 6 5 2 4", "1 0 3 6 5 2 4"], 0,
                    "Block 0 (l = 0..2) sorts r upward, block 1 (l = 3..5) sorts r downward, block 2 upward again."),
            predict(_mo("--cnt[a[i]]"), ["2 3 3", "2 3 4", "3 3 3", "2 4 3"], 0,
                    "[0, 2] has {1, 2}, [1, 5] has {1, 2, 3}, [3, 6] has {2, 3, 4}."),
            concept("Mo's algorithm with B = √n, n = q = 2·10⁵. Roughly how many pointer moves?",
                    ["On the order of 10⁸", "About 2·10⁵", "About 4·10¹⁰", "About 4·10⁵ log n"], 0,
                    "O((n + q)√n): between about 10⁸ and 2·10⁸ in the worst case, usually less with the odd-even trick. Comfortable with O(1) add/remove."),
            concept("Which query type is a poor fit for plain Mo's algorithm?",
                    ["Range minimum, because removing the minimum needs the next one", "Number of distinct values in [l, r]",
                     "Number of pairs of equal values in [l, r]", "Sum of [l, r]"], 0,
                    "Removal must be cheap. For min you'd need a multiset (log factor) or the rollback-only variant of Mo's."),
            concept("What block size does Mo's with point updates use?",
                    ["About n^(2/3)", "About √n", "About log n", "n / 2"], 0,
                    "Balancing three pointers (l, r and time) gives B ≈ n^(2/3) and O(n^(5/3)) total."),
            review("An AI's Mo's solution sorts queries like this. It TLEs on n = q = 2·10⁵. Why?", """
                sort(q.begin(), q.end(), [](const Query& x, const Query& y) {
                    if (x.l != y.l) return x.l < y.l;
                    return x.r < y.r;
                });
                """, ["Line 2: sorting by l itself (not l / B) lets r jump across the array for every query: O(n·q)",
                      "Line 3: r must be sorted descending", "Line 1: the lambda must capture by reference", "Nothing is wrong"], 0,
                   "Grouping l into blocks is what bounds the right pointer's movement."),
            review("An AI moves Mo's pointers like this. Counts go negative on some inputs. Why?", """
                while (curL < l) removeAt(curL++);
                while (curR > r) removeAt(curR--);
                while (curL > l) addAt(--curL);
                while (curR < r) addAt(++curR);
                """, ["Lines 1-2 shrink before expanding, so they can remove elements that were never added",
                      "Line 3 should use curL-- instead of --curL", "Line 4 should be curR++", "Nothing is wrong"], 0,
                   "If the next query lies entirely to the right, shrinking first walks curL past curR. Expand first, then shrink."),
            scenario("An app logs 2·10⁵ city codes and asks 2·10⁵ offline questions 'how many distinct cities between log l and log r?'. Simplest fast approach?",
                     ["Mo's algorithm with a frequency array", "A sparse table of distinct counts",
                      "A std::set per query", "Prefix sums of city codes"], 0,
                     "Distinct counts can't be merged from halves cheaply, but they update in O(1) when one element enters or leaves."),
            scenario("Updates are rare and queries frequent, and the static version of the problem has an easy O(n) rebuild. What's a sqrt-style plan?",
                     ["Buffer updates; each query uses the static structure plus a scan of the buffer; rebuild every √q updates",
                      "Rebuild after every update", "Never rebuild and scan all updates per query", "Use Mo's without timestamps"], 0,
                     "Balancing O(n) rebuilds against O(buffer) per query gives O((n + q)√q)."),
            fill("Fill in removeAt so the distinct count drops when the last copy leaves (prints `2 3 3`).", _mo("____"),
                 ["--cnt[a[i]]", "cnt[a[i]]--", "cnt[a[i]]", "++cnt[a[i]]"], 0,
                 "Decrement first, then test: the count hits 0 exactly when the last copy leaves.", expect="2 3 3"),
            order("Put the steps of Mo's algorithm in order (prints them).", [
                "vector<string> s;",
                "s.push_back(\"sort by block of l, then r\");",
                "s.push_back(\"start with an empty window\");",
                "s.push_back(\"expand to cover the query\");",
                "s.push_back(\"shrink to fit the query\");",
                "s.push_back(\"store the answer by index\");",
                "for (size_t i = 0; i < s.size(); i++) cout << s[i] << (i + 1 < s.size() ? \"; \" : \"\\n\");",
            ], "Sort once, then for each query expand, shrink and record the answer at its original index.",
                expect="sort by block of l, then r; start with an empty window; expand to cover the query; shrink to fit the query; store the answer by index"),
        ],
        hook=hook(
            "Mo's algorithm is a delivery rider who sorts the day's orders by neighbourhood before leaving: within one neighbourhood they just keep riding forward, instead of zig-zagging across the whole city for every parcel.",
            "Sort by (l / B, r), expand then shrink, keep add and remove O(1).",
        ),
    ),
    topic(
        "cp-ds-hashing", "Hashing in contests and anti-hash tests", "interview", 3, 5, 26,
        covers=[
            "unordered_map pitfalls and custom hashes (splitmix64)",
            "Polynomial string hashing with two mods",
            "Hashing sets and multisets (XOR or sum hashing)",
            "Birthday paradox and collision odds",
            "gp_hash_table",
            "When to use a sorted vector instead",
        ],
        brief=md("""
            - In libstdc++, `std::hash` of an integer is the integer itself and bucket counts are known primes, so a hacker can put every key in one bucket: O(n) per operation.
            - Fix: a custom hash that mixes bits (**splitmix64**) with a seed taken from the clock, so the hacker can't predict it.
            - **Polynomial hash:** `h = (h · B + c) mod M`; prefix hashes give any substring's hash in O(1). Use **two mods** (or 2⁶¹ - 1) and a random base.
            - **Set hashing:** map each value to a random 64-bit number; XOR for sets (pairs cancel), sum for multisets.
            - **Birthday paradox:** k hashes in a space of size N likely collide once k ≈ √N; 10⁵ hashes mod 10⁹+7 almost surely do.
            - `gp_hash_table` (pbds) is often faster than `unordered_map`; give it the same custom hash.
            - **Trap:** hashing modulo 2⁶⁴ (just letting `unsigned long long` overflow) is broken by Thue-Morse strings for every base.
        """),
        deep=md("""
            ### Why unordered_map gets hacked
            `unordered_map<long long, int>` puts key x into bucket `x % bucket_count`. GCC's bucket counts are fixed primes, and the default hash returns x unchanged. Inserting multiples of one of those primes puts every key in a single chain, turning 2·10⁵ insertions into about 2·10¹⁰ comparisons. On Codeforces this is a standard hack.

            ```cpp
            struct SplitMix {
                static uint64_t mix(uint64_t x) {
                    x += 0x9e3779b97f4a7c15ULL;
                    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
                    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
                    return x ^ (x >> 31);
                }
                size_t operator()(uint64_t x) const {
                    static const uint64_t seed = chrono::steady_clock::now().time_since_epoch().count();
                    return mix(x + seed);
                }
            };
            unordered_map<long long, int, SplitMix> cnt;
            cnt.reserve(1 << 18);                      // avoids repeated rehashing
            ```

            The mix spreads every input bit across the output; the seed changes every run, so a precomputed anti-hash test doesn't work. For pairs, combine: `mix(a * 1000003 + b)` or `mix(a) ^ (mix(b) >> 1)`.

            **gp_hash_table** from `<ext/pb_ds/assoc_container.hpp>` uses open addressing and is often noticeably faster: `gp_hash_table<long long, int, SplitMix> g;`. It has the same weakness without a custom hash.

            ### Polynomial string hashing
            Treat the string as a number in base B modulo M:

            ```cpp
            h[i + 1] = (h[i] * B + s[i]) % M;          // prefix hashes
            pw[i + 1] = pw[i] * B % M;
            long long get(int l, int r) { return (h[r] - h[l] * pw[r - l] % M + M) % M; }   // s[l..r)
            ```

            Two equal substrings always get equal hashes; different ones collide with probability about 1/M for a random base. Rules:
            - Keep values below M < 2³¹ so products fit in `long long`, or use M = 2⁶¹ - 1 with `__int128` multiplication.
            - Pick B at random in [256, M - 1]: a fixed base can be attacked.
            - Use **two** independent mods (e.g. 10⁹+7 and 998244353) when you compare many hashes. A pair behaves like one hash of about 60 bits.
            - Never rely on `unsigned long long` overflow alone: the Thue-Morse string makes many substrings collide modulo 2⁶⁴ for any base.

            Uses: comparing substrings in O(1), longest palindrome or repeated substring with binary search, counting distinct substrings of a fixed length, checking whether a rotated string matches.

            ### Hashing sets and multisets
            Assign each value v a random 64-bit `r[v]` (e.g. `mix(v + seed)`).

            - **Multiset:** `H = Σ r[v]` (mod 2⁶⁴). Two multisets are equal iff their sums match, with high probability. Prefix sums of r over an array give the hash of any subarray's multiset in O(1): "is a[l..r] a permutation of b[x..y]?"
            - **Set or parity:** `H = XOR r[v]`. Values appearing an even number of times cancel, which is exactly right for "does every value appear an even number of times in this range?" and wrong for general multisets: {1, 2, 2} and {1, 3, 3} both XOR to `r[1]`.

            ### Birthday paradox
            With k random values in a space of size N, the chance of at least one collision is about `1 - exp(-k² / 2N)`.

            | k hashes | N = 10⁹+7 | N ≈ 2⁶¹ or two mods |
            |---|---|---|
            | 10³ | about 0.05% | negligible |
            | 10⁵ | about 99% | negligible |
            | 10⁶ | certain | about 2·10⁻⁷ |

            Comparing one pair needs only 1/N, but storing 10⁵ hashes in a set and asking "are any two equal?" compares all pairs at once. That's why a single 10⁹-sized mod fails on large inputs.

            ### When a sorted vector is better
            If all keys are known up front, `sort` + `unique` + `lower_bound` (coordinate compression) gives O(log n) lookups with no hashing risk, much better cache behaviour and deterministic output order. For counting frequencies of a static array, sorting and scanning runs of equal values is usually faster than any hash map. Reach for a hash map when keys arrive online or the key space is huge and sparse.

            Use it when: you need O(1) average lookups on adversarial input, or O(1) comparisons of strings, sets or subarrays.
        """),
        interview=[
            card("Why can an unordered_map solution TLE after a Codeforces hack?",
                 "GCC's default integer hash is the identity and bucket counts are predictable primes, so crafted keys all fall into one bucket and each operation becomes O(n). A randomly seeded splitmix64 hash (or a sorted structure) fixes it.",
                 twists=["Would `reserve()` alone prevent the attack?"], trap=True),
            card("How do you compare two substrings in O(1)?",
                 "Precompute prefix polynomial hashes and powers; the hash of `s[l..r)` is `h[r] - h[l] · B^(r-l)` modulo M. Equal hashes mean equal strings with high probability; use two mods to make collisions negligible.",
                 twists=["Why is a random base safer than base 31?", "Why is hashing mod 2⁶⁴ unsafe?"]),
            card("How likely is a collision among 10⁵ hashes modulo 10⁹+7?",
                 "By the birthday bound, about `1 - exp(-k²/2N)` = `1 - e⁻⁵`, around 99%. With two mods (about 10¹⁸ space) it's negligible.",
                 twists=["Why is one comparison safe while 10⁵ stored hashes aren't?"]),
            card("Check many times whether two subarrays contain the same multiset of values.",
                 "Map each value to a random 64-bit number and build prefix sums of those numbers; the subarray sums act as multiset hashes, compared in O(1).",
                 twists=["Why does XOR fail here but work for 'every value appears an even number of times'?"]),
            card("When would you avoid a hash map entirely?",
                 "When keys are known in advance: compress with a sorted vector and binary search, or count with sort-and-scan. It's deterministic, cache-friendly and can't be hacked.",
                 twists=["Which is faster for counting 10⁶ ints: unordered_map or sort + scan? Why?"]),
        ],
        checks=[
            predict(_hash("r - l"), ["1 0", "0 0", "1 1", "0 1"], 0,
                    "In \"cabab\", s[1..3) and s[3..5) are both \"ab\"; s[2..4) is \"ba\"."),
            predict("""
                auto mix = [](unsigned long long x) {
                    x += 0x9e3779b97f4a7c15ULL;
                    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
                    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
                    return x ^ (x >> 31);
                };
                vector<int> A{1, 2, 2}, B{1, 3, 3};
                unsigned long long xa = 0, xb = 0, sa = 0, sb = 0;
                for (int x : A) xa ^= mix(x), sa += mix(x);
                for (int x : B) xb ^= mix(x), sb += mix(x);
                cout << (xa == xb) << " " << (sa == sb) << "\\n";
                """, ["1 0", "0 0", "0 1", "1 1"], 0,
                    "XOR cancels the pairs, so both multisets hash to mix(1): a false match. Sums keep the counts and differ."),
            predict("""
                cout << fixed << setprecision(3) << 1 - exp(-1e12 / (2 * 1e9)) << " " << 1 - exp(-1e12 / (2 * 2.3e18)) << "\\n";
                """, ["1.000 0.000", "0.001 0.000", "1.000 1.000", "0.500 0.000"], 0,
                    "10⁶ hashes in a space of 10⁹ collide almost surely; in a space of about 2⁶¹ the chance is about 2·10⁻⁷."),
            predict("""
                string s = "abcabca";
                int n = s.size(), L = 3;
                const long long M1 = 1000000007, M2 = 998244353, B = 911382323;
                set<pair<long long, long long>> seen;
                for (int i = 0; i + L <= n; i++) {
                    long long h1 = 0, h2 = 0;
                    for (int j = i; j < i + L; j++) h1 = (h1 * B + s[j]) % M1, h2 = (h2 * B + s[j]) % M2;
                    seen.insert({h1, h2});
                }
                cout << seen.size() << "\\n";
                """, ["3", "5", "7", "2"], 0, "The length-3 windows are abc, bca, cab, abc, bca: three distinct."),
            concept("Why does `unordered_map<long long, int>` with the default hash fail against anti-hash tests on GCC?",
                    ["std::hash of an integer is the identity, so keys sharing a remainder modulo the bucket count collide",
                     "unordered_map is a balanced tree", "It can't store negative keys", "It uses too much memory"], 0,
                    "Predictable hash plus predictable bucket counts means the adversary controls collisions."),
            concept("Which hash correctly says whether two multisets are equal (with high probability)?",
                    ["The sum of random 64-bit values per element", "The XOR of random 64-bit values per element",
                     "The XOR of the raw values", "The maximum element"], 0, "XOR cancels repeated values; the sum keeps multiplicities."),
            review("An AI wrote this string hash. It gives wrong answers on long strings. Why?", """
                int h = 0;
                for (char c : s) h = (h * 131 + c) % 1000000007;
                """, ["Line 2: h * 131 can reach about 1.3·10¹¹ and overflows int before the %", "Line 2: 131 must be prime",
                      "Line 1: h must start at 1", "Nothing is wrong"], 0,
                   "The product is computed in int and overflows (undefined behaviour). Use long long for h."),
            review("An AI hashes substrings like this for speed, with no modulus. A hacker breaks it. Why?", """
                unsigned long long h[N + 1], pw[N + 1];
                for (int i = 0; i < n; i++) {
                    h[i + 1] = h[i] * 131 + s[i];       // wraps modulo 2^64
                    pw[i + 1] = pw[i] * 131;
                }
                """, ["Modulo 2⁶⁴, Thue-Morse strings give many equal hashes for different substrings, for any base",
                      "Line 3: unsigned overflow is undefined behaviour", "Line 4: pw must start at 0", "Nothing is wrong"], 0,
                   "Unsigned wrap-around is well defined but algebraically weak. Use a prime modulus (two mods, or 2⁶¹ - 1)."),
            scenario("Your accepted unordered_map solution was hacked with TLE after the round. What's the most robust fix?",
                     ["A splitmix64 hash with a clock-based seed (or switch to a sorted vector / map)", "Call reserve() with a bigger number",
                      "Switch to unordered_set", "Use int keys instead of long long"], 0,
                     "Only an unpredictable hash or a hash-free structure removes the adversary's control."),
            scenario("You must answer 2·10⁵ queries 'is a[l..r] a rearrangement of b[x..y]?' on arrays of values up to 10⁹. What do you do?",
                     ["Map each value to a random 64-bit number and compare prefix-sum differences", "Sort both ranges per query",
                      "XOR the raw values", "Compare the sums of the raw values"], 0,
                     "Random-weight sums are O(1) per query and distinguish multisets with high probability; raw sums and XORs are easy to fool."),
            fill("Fill in the power so `get(l, r)` hashes s[l..r) (prints `1 0`).", _hash("____"),
                 ["r - l", "r", "l", "r - l + 1"], 0,
                 "Subtracting h[l] shifted up by the substring's length leaves just s[l..r).", expect="1 0"),
            order("Put the lines in order to compare s[0..2) and s[2..4) of \"abab\" (prints 1).", [
                "string s = \"abab\"; const long long M = 1000000007, B = 131;",
                "vector<long long> h(s.size() + 1, 0), pw(s.size() + 1, 1);",
                "for (size_t i = 0; i < s.size(); i++) h[i + 1] = (h[i] * B + s[i]) % M, pw[i + 1] = pw[i] * B % M;",
                "auto get = [&](int l, int r) { return (h[r] - h[l] * pw[r - l] % M + M) % M; };",
                "cout << (get(0, 2) == get(2, 4)) << \"\\n\";",
            ], "Constants, arrays, prefix build, the substring formula, then the comparison.", expect="1"),
        ],
        hook=hook(
            "A hash is a fingerprint: two people almost never share one, but in a stadium of 10⁵ fans with only a billion possible prints, two matches are nearly certain. Use two fingers, and keep the scanner's settings secret from the crowd.",
            "Random base, two mods, seeded splitmix64; sum for multisets, XOR for parity.",
        ),
    ),
    topic(
        "cp-ds-monotonic", "Monotonic stacks and deques in contests", "core", 3, 5, 22,
        covers=[
            "Previous and next smaller elements",
            "Counting subarrays where an element is the minimum",
            "Sliding window min and max",
            "Histogram-type problems",
            "Monotonic queues in DP",
            "Amortised O(n)",
        ],
        brief=md("""
            - A **monotonic stack** keeps indices whose values only increase (or decrease). Before pushing i, pop everything that can never be an answer again.
            - **Previous smaller:** pop while `a[top] >= a[i]`; the top left over is the answer (or none). Next smaller: same scan from the right.
            - **Element as minimum:** with `L` = previous strictly smaller and `R` = next smaller-or-equal, `a[i]` is the minimum of `(i - L) · (R - i)` subarrays; ties count once.
            - **Sliding window max:** a deque of indices with decreasing values; drop the front once it leaves the window.
            - **Histogram:** the largest rectangle uses each bar as the height with its nearest smaller bars as walls.
            - **DP:** `dp[i] = cost[i] + min(dp[i-k..i-1])` uses a deque for the window minimum, O(n) instead of O(nk).
            - Every index is pushed and popped at most once: **O(n) total**.
            - **Trap:** strict comparisons on both sides double-count subarrays with equal minimums.
        """),
        deep=md("""
            ### Previous and next smaller
            ```cpp
            vector<int> left(n), st;
            for (int i = 0; i < n; i++) {
                while (!st.empty() && a[st.back()] >= a[i]) st.pop_back();
                left[i] = st.empty() ? -1 : st.back();      // previous strictly smaller
                st.push_back(i);
            }
            ```

            Anything popped is no smaller than `a[i]` and further left, so for every later index `a[i]` is an equally good or better candidate. That's the whole argument, and it also gives the complexity: each index is pushed once and popped at most once, so the nested loop is O(n) in total, even though one step may pop many.

            Swap the comparison for "previous greater", run right to left for "next", and use `>` vs `>=` to choose strict or non-strict. Stock-span style questions ("for each day, how many consecutive previous days had a price ≤ today's?") are `i - previousGreater(i)`.

            ### Contribution counting
            Sum of the minimum over all subarrays: `a[i]` is the minimum for subarrays starting after `L[i]` and ending before `R[i]`, so it contributes `a[i] · (i - L[i]) · (R[i] - i)`.

            ```cpp
            // L: previous strictly smaller (pop >=), R: next smaller or equal (pop >)
            for (int i = 0; i < n; i++) total += a[i] * (i - L[i]) * (R[i] - i);
            ```

            With duplicates, the subarray `[2, 2]` has two equal candidates for "the minimum". Making one side strict and the other non-strict assigns it to exactly one of them. Use `long long`: with n = 2·10⁵ and values up to 10⁹ the true answer can exceed even `long long`, so problems usually ask for it modulo a prime. Max, and "max minus min summed over subarrays", work the same way.

            ### Sliding window minimum and maximum
            ```cpp
            deque<int> dq;                                     // values decreasing from front to back
            for (int i = 0; i < n; i++) {
                while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                dq.push_back(i);
                if (dq.front() <= i - k) dq.pop_front();       // left the window
                if (i >= k - 1) best.push_back(a[dq.front()]);
            }
            ```

            Store indices, not values: you need them to know when the front expires. A sensor log of 10⁶ temperatures with "hottest in each 60-second window" runs in a few milliseconds. The same deque handles two-pointer windows whose size changes ("longest subarray with max - min ≤ d": keep a max-deque and a min-deque and move the left end while the condition fails).

            ### Histogram problems
            Largest rectangle under a histogram: each bar is the height of some candidate rectangle extending to its nearest smaller bars on each side. One pass with a sentinel 0 at the end:

            ```cpp
            h.push_back(0);
            for (int i = 0; i < (int)h.size(); i++) {
                while (!st.empty() && h[st.back()] >= h[i]) {
                    long long height = h[st.back()]; st.pop_back();
                    int left = st.empty() ? -1 : st.back();
                    best = max(best, height * (i - left - 1));
                }
                st.push_back(i);
            }
            ```

            The largest all-ones rectangle in a binary grid runs this per row, with `h[j]` = consecutive ones above, giving O(n·m).

            ### Monotonic queue in DP
            "Jump forward at most k steps; landing on cell i costs c[i]; minimise the total" is `dp[i] = c[i] + min(dp[i-k..i-1])`. Keep a deque of indices with increasing dp values; the front is the window minimum.

            ```cpp
            for (int i = 1; i < n; i++) {
                if (dq.front() < i - k) dq.pop_front();
                dp[i] = c[i] + dp[dq.front()];
                while (!dq.empty() && dp[dq.back()] >= dp[i]) dq.pop_back();
                dq.push_back(i);
            }
            ```

            This turns O(nk) into O(n) and is the base of bounded-knapsack and many "window" DP optimisations covered in the DP stage.

            Use it when: each element needs its nearest bigger or smaller neighbour, or you need a min/max over a window that slides forward.
        """),
        interview=[
            card("Find, for every element, the nearest smaller element to its left in O(n).",
                 "Scan left to right with a stack of indices; pop while the top's value is ≥ the current value; the remaining top is the answer; push the current index. Each index is pushed and popped once.",
                 twists=["Why is it O(n) when there's a while loop inside the for loop?", "What changes for 'nearest smaller or equal'?"]),
            card("Compute the sum of minimums of all subarrays.",
                 "For each i, count subarrays where a[i] is the minimum: (i - previous strictly smaller) × (next smaller-or-equal - i). Sum a[i] times that count. O(n) with two monotonic stacks.",
                 twists=["What goes wrong with strict comparisons on both sides?"], trap=True),
            card("Maximum in every window of size k, in O(n).",
                 "A deque of indices whose values decrease: pop smaller values from the back before pushing, drop the front once it leaves the window, and read the front as the max.",
                 twists=["Why store indices rather than values?", "How would you get the median of each window instead?"]),
            card("Largest rectangle in a histogram.",
                 "Each bar's best rectangle spans to its nearest smaller bars. A monotonic stack finds them in one pass; with a sentinel 0 at the end every bar is popped and evaluated once.",
                 twists=["Extend it to the largest rectangle of 1s in a binary matrix."]),
        ],
        checks=[
            predict("""
                vector<int> a{3, 1, 4, 1, 5, 9, 2, 6};
                vector<int> st, ps(a.size());
                for (int i = 0; i < (int)a.size(); i++) {
                    while (!st.empty() && a[st.back()] >= a[i]) st.pop_back();
                    ps[i] = st.empty() ? -1 : st.back();
                    st.push_back(i);
                }
                for (int x : ps) cout << x << " ";
                cout << "\\n";
                """, ["-1 -1 1 -1 3 4 3 6", "-1 -1 1 1 3 4 3 6", "-1 0 1 2 3 4 5 6", "-1 -1 1 -1 3 4 4 6"], 0,
                    "Popping on `>=` keeps only strictly smaller values, so the second 1 has no previous smaller element."),
            predict("""
                auto sumMins = [](const vector<long long>& a) {
                    int n = a.size();
                    vector<int> L(n), R(n), st;
                    for (int i = 0; i < n; i++) {
                        while (!st.empty() && a[st.back()] >= a[i]) st.pop_back();
                        L[i] = st.empty() ? -1 : st.back();
                        st.push_back(i);
                    }
                    st.clear();
                    for (int i = n - 1; i >= 0; i--) {
                        while (!st.empty() && a[st.back()] > a[i]) st.pop_back();
                        R[i] = st.empty() ? n : st.back();
                        st.push_back(i);
                    }
                    long long total = 0;
                    for (int i = 0; i < n; i++) total += a[i] * (i - L[i]) * (R[i] - i);
                    return total;
                };
                cout << sumMins({3, 1, 2, 4}) << " " << sumMins({2, 2}) << "\\n";
                """, ["17 6", "17 8", "16 6", "17 4"], 0,
                    "Ten subarrays of {3, 1, 2, 4} have minimums summing to 17; {2, 2} has [2], [2], [2, 2] for 6, each counted once."),
            predict("""
                vector<int> a{4, 2, 12, 3, 8, 7, 1, 5};
                int k = 3;
                deque<int> dq;
                for (int i = 0; i < (int)a.size(); i++) {
                    while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                    dq.push_back(i);
                    if (dq.front() <= i - k) dq.pop_front();
                    if (i >= k - 1) cout << a[dq.front()] << " ";
                }
                cout << "\\n";
                """, ["12 12 12 8 8 7", "12 12 12 8 8 8", "4 12 12 12 8 8", "12 12 8 8 7 5"], 0,
                    "The six windows have maximums 12, 12, 12, 8, 8, 7."),
            predict("""
                vector<long long> h{2, 4, 4, 1, 5, 5, 5};
                h.push_back(0);
                vector<int> st;
                long long best = 0;
                for (int i = 0; i < (int)h.size(); i++) {
                    while (!st.empty() && h[st.back()] >= h[i]) {
                        long long height = h[st.back()]; st.pop_back();
                        int left = st.empty() ? -1 : st.back();
                        best = max(best, height * (i - left - 1));
                    }
                    st.push_back(i);
                }
                cout << best << "\\n";
                """, ["15", "8", "7", "10"], 0, "Three bars of height 5 give 15; the two 4s give 8 and the full width at height 1 gives 7."),
            predict("""
                vector<long long> c{0, 5, 2, 8, 1, 7, 3};
                int n = c.size(), k = 2;
                vector<long long> dp(n);
                deque<int> dq;
                dp[0] = c[0]; dq.push_back(0);
                for (int i = 1; i < n; i++) {
                    if (dq.front() < i - k) dq.pop_front();
                    dp[i] = c[i] + dp[dq.front()];
                    while (!dq.empty() && dp[dq.back()] >= dp[i]) dq.pop_back();
                    dq.push_back(i);
                }
                cout << dp[n - 1] << "\\n";
                """, ["6", "5", "3", "26"], 0, "The cheapest path with jumps of at most 2 lands on 0, 2, 1, 3: total 6."),
            concept("Why is a monotonic stack scan O(n) despite the inner while loop?",
                    ["Each index is pushed once and popped at most once, so all pops together are at most n",
                     "The inner loop runs at most once per step", "The stack never holds more than log n items", "It isn't; it's O(n log n)"], 0,
                    "Amortised analysis: total pops can't exceed total pushes."),
            concept("For 'sum of subarray minimums' with duplicates, which pair of boundaries counts each subarray exactly once?",
                    ["Previous strictly smaller and next smaller-or-equal", "Previous strictly smaller and next strictly smaller",
                     "Previous smaller-or-equal and next smaller-or-equal", "Any pair; duplicates don't matter"], 0,
                    "One strict side and one non-strict side assigns a tied minimum to exactly one index."),
            review("An AI wrote sliding-window maximum. Its answers are too large on some tests. Why?", """
                deque<int> dq;
                for (int i = 0; i < n; i++) {
                    while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                    dq.push_back(i);
                    if (i >= k - 1) out.push_back(a[dq.front()]);
                }
                """, ["It never pops the front when that index leaves the window, so an old maximum stays forever",
                      "Line 3: must use < instead of <=", "Line 4: should push a[i], not i", "Nothing is wrong"], 0,
                   "Add `if (dq.front() <= i - k) dq.pop_front();` before reading the front."),
            review("An AI computes the sum of subarray minimums. On arrays with repeated values the answer is too big. Why?", """
                // L[i]: previous index with a[L] < a[i]   (pop while a[top] >= a[i])
                // R[i]: next index with a[R] < a[i]       (pop while a[top] >= a[i])
                for (int i = 0; i < n; i++) total += a[i] * (i - L[i]) * (R[i] - i);
                """, ["Both sides are strict, so a subarray with two equal minimums is counted for both of them",
                      "The product must be (i - L[i]) + (R[i] - i)", "L should be the previous greater element", "Nothing is wrong"], 0,
                   "Make one side non-strict (next smaller-or-equal) so each tie belongs to exactly one index."),
            scenario("A weather station stores 10⁶ readings and needs the hottest reading in every 60-reading window. What's the right tool?",
                     ["A deque-based monotonic queue: O(n) total", "A max over each window: O(60n) is just as good always",
                      "A std::set erased and inserted per step", "Sorting each window"], 0,
                     "The deque gives O(1) amortised per window; a set would work but costs O(n log k) with a bigger constant."),
            fill("Fill in the comparison so `ps[i]` is the previous strictly smaller index (prints `-1 -1 1 -1 3 4 3 6`).", """
                vector<int> a{3, 1, 4, 1, 5, 9, 2, 6};
                vector<int> st, ps(a.size());
                for (int i = 0; i < (int)a.size(); i++) {
                    while (!st.empty() && a[st.back()] ____ a[i]) st.pop_back();
                    ps[i] = st.empty() ? -1 : st.back();
                    st.push_back(i);
                }
                for (int x : ps) cout << x << " ";
                cout << "\\n";
                """, [">=", ">", "<=", "<"], 0,
                 "Pop everything not strictly smaller, including equal values.", expect="-1 -1 1 -1 3 4 3 6"),
            order("Put the lines in order: sliding-window minimum with k = 2 (prints `2 2 3 3`).", [
                "vector<int> a{5, 2, 6, 3, 7}; int k = 2;",
                "deque<int> dq;",
                "for (int i = 0; i < (int)a.size(); i++) {",
                "    while (!dq.empty() && a[dq.back()] >= a[i]) dq.pop_back();",
                "    dq.push_back(i);",
                "    if (dq.front() <= i - k) dq.pop_front();",
                "    if (i >= k - 1) cout << a[dq.front()] << \" \";",
                "}",
                "cout << \"\\n\";",
            ], "Clean the back, push, expire the front, then read the answer once the first window is full.", expect="2 2 3 3"),
        ],
        hook=hook(
            "A monotonic stack is a queue at a cricket stadium gate where anyone shorter than the newcomer stops being able to see the field and leaves. Whoever is left in front is the nearest person who can still block the newcomer's view.",
            "Pop what can never be the answer again; every index enters and leaves once.",
        ),
    ),
    topic(
        "cp-ds-treap", "Treaps and implicit treaps", "mastery", 2, 7, 32,
        covers=[
            "Random priorities and expected depth",
            "Split and merge",
            "Implicit keys for sequence operations",
            "Reversing a range",
            "Order statistics",
            "Treaps vs pbds vs segment trees",
        ],
        brief=md("""
            - A **treap** is a binary search tree by key and a heap by a **random priority**. Random priorities make the shape a random BST: expected depth O(log n).
            - **split(t, k)** cuts a tree into keys < k and keys ≥ k; **merge(a, b)** joins two trees when all of a precedes all of b. Both O(log n) expected.
            - Insert = split, then merge with a new node in the middle. Erase = split out the key and merge the rest.
            - **Implicit treap:** no stored keys; position comes from left-subtree sizes. Split by count to insert, delete, cut or paste anywhere in a sequence.
            - **Reverse a range:** split out `[l, r]`, flip a lazy `rev` flag, merge back. Push the flag before touching children.
            - Subtree sizes give **k-th element** and rank in O(log n).
            - **Trap:** priorities that aren't random (like the key itself) turn the treap into a linked list on sorted input.
        """),
        deep=md("""
            ### Why random priorities work
            If priorities are random and distinct, the node with the highest priority is the root, and it's equally likely to be any key. That's exactly how a random BST is built, so the expected depth of every node is about 2 ln n, roughly 23 for n = 10⁵. No rotations or colour rules: randomness keeps it balanced in expectation. Use `mt19937` seeded with the clock in contests; a fixed seed is fine for testing.

            ### Split and merge
            For an implicit treap (split by count), with lazy reversal:

            ```cpp
            struct Node {
                int val, pri, sz;
                bool rev;
                Node *l, *r;
                Node(int v) : val(v), pri(rng()), sz(1), rev(false), l(nullptr), r(nullptr) {}
            };
            int sz(Node* t) { return t ? t->sz : 0; }
            void pull(Node* t) { t->sz = 1 + sz(t->l) + sz(t->r); }
            void push(Node* t) {
                if (t && t->rev) {
                    swap(t->l, t->r);
                    if (t->l) t->l->rev = !t->l->rev;
                    if (t->r) t->r->rev = !t->r->rev;
                    t->rev = false;
                }
            }
            void split(Node* t, int k, Node*& a, Node*& b) {      // first k elements into a
                if (!t) { a = b = nullptr; return; }
                push(t);
                if (sz(t->l) < k) { split(t->r, k - sz(t->l) - 1, t->r, b); a = t; }
                else { split(t->l, k, a, t->l); b = t; }
                pull(t);
            }
            Node* merge(Node* a, Node* b) {
                if (!a || !b) return a ? a : b;
                if (a->pri > b->pri) { push(a); a->r = merge(a->r, b); pull(a); return a; }
                push(b); b->l = merge(a, b->l); pull(b); return b;
            }
            ```

            In `split`, if the left subtree holds fewer than k elements, the root and its left subtree go to `a`, and we still need `k - sz(left) - 1` more from the right subtree. A keyed treap compares `t->key < key` instead of sizes.

            ### Sequence operations with implicit keys
            Because positions come from sizes, every operation is "split into pieces, rearrange, merge":

            - Insert x at position p: `split(root, p, a, b); root = merge(merge(a, new Node(x)), b);`
            - Delete position p: split into `[0, p)`, `[p]`, `[p + 1, n)`; merge the outer two.
            - Cut `[l, r]` and paste at the end: split three ways, merge as `a + c + b`.
            - Reverse `[l, r]`: split three ways, flip `b->rev`, merge back.

            ```cpp
            Node *a, *b, *c;
            split(root, l, a, b);
            split(b, r - l + 1, b, c);
            b->rev = !b->rev;
            root = merge(merge(a, b), c);
            ```

            Each costs O(log n) expected. Aggregates (sum, min) and other lazy tags (add, assign) go in `pull` and `push` exactly as in a lazy segment tree, so one structure can reverse, cut, paste and answer range sums: the "rope" problems, like editing a playlist or a text buffer with 2·10⁵ operations.

            ### Order statistics
            With sizes, the k-th smallest in a keyed treap walks down: if `k ≤ sz(left)` go left, if it's `sz(left) + 1` return the root, else go right with `k - sz(left) - 1`. The rank of x is the size of the left part after `split(root, x)`. That's what pbds's ordered_set gives you, but here you can add your own data.

            ### Which structure?
            | need | best fit |
            |---|---|
            | ranks / k-th in a dynamic set | pbds ordered_set (least code) |
            | range queries and updates on a fixed-size array | segment tree (fastest, simplest) |
            | insert or delete in the middle of a sequence | implicit treap |
            | reverse, cut and paste ranges | implicit treap |
            | persistent sequence | persistent treap (copy on split/merge) |

            Treaps have a larger constant than segment trees (pointers, recursion, random memory access): plan for a few million split/merge calls per second at most. Allocate nodes from a static pool to avoid `new` overhead, and remember recursion depth is O(log n) only in expectation.

            Use it when: the sequence itself changes shape, with elements moving, inserted in the middle or reversed.
        """),
        interview=[
            card("Why is a treap balanced in expectation?",
                 "Its shape equals the random BST you'd get by inserting keys in decreasing order of their random priorities, and random BSTs have expected depth O(log n). The bound holds for any input because the randomness comes from the priorities, not the data.",
                 twists=["What happens if every priority equals the key?", "Can an adversary choose inputs that make your treap deep?"]),
            card("Explain split and merge.",
                 "split(t, k) recursively decides whether the root goes left or right of the cut and splits one child; merge(a, b) makes the higher-priority root the new root and merges into one of its children. Each walks one root-to-leaf path: O(log n) expected.",
                 twists=["What precondition does merge(a, b) need?"]),
            card("How does an implicit treap index elements without keys?",
                 "A node's position is the number of nodes before it in the in-order walk: the size of its left subtree plus everything to the left on the path from the root. Splits compare k with left sizes instead of keys.",
                 twists=["Why can't a keyed BST support 'insert at position 5' efficiently?"]),
            card("Reverse a[l..r] many times and print the final array.",
                 "An implicit treap with a lazy reverse flag: split out the range, toggle the flag on its root, merge back. Push swaps children and passes the flag down before any access.",
                 twists=["What breaks if split doesn't push first?"], trap=True),
            card("Treap, pbds, or segment tree?",
                 "pbds for ranks and k-th in a dynamic set; segment tree for range queries on a fixed array; treap when the sequence changes shape (middle inserts, cut/paste, reversals) or you need custom augmented data with order statistics.",
                 twists=["Which has the smallest constant factor?"]),
        ],
        checks=[
            predict(_treap("k - sz(t->l) - 1"), ["1 2 6 5 4 3 7 8", "1 2 8 7 6 5 4 3", "1 6 5 4 3 2 7 8", "1 2 3 4 5 6 7 8"], 0,
                    "Positions 2..5 (values 3 4 5 6) are reversed; the rest stay in place. The random priorities don't change the result."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                mt19937 rng(7);
                struct Node {
                    int key, pri, sz;
                    Node *l, *r;
                    Node(int k) : key(k), pri(rng()), sz(1), l(nullptr), r(nullptr) {}
                };
                int sz(Node* t) { return t ? t->sz : 0; }
                void pull(Node* t) { t->sz = 1 + sz(t->l) + sz(t->r); }
                void split(Node* t, int key, Node*& a, Node*& b) {     // keys < key go to a
                    if (!t) { a = b = nullptr; return; }
                    if (t->key < key) { split(t->r, key, t->r, b); a = t; }
                    else { split(t->l, key, a, t->l); b = t; }
                    pull(t);
                }
                Node* merge(Node* a, Node* b) {
                    if (!a || !b) return a ? a : b;
                    if (a->pri > b->pri) { a->r = merge(a->r, b); pull(a); return a; }
                    b->l = merge(a, b->l); pull(b); return b;
                }
                int kth(Node* t, int k) {                               // 1-based
                    int left = sz(t->l);
                    if (k <= left) return kth(t->l, k);
                    if (k == left + 1) return t->key;
                    return kth(t->r, k - left - 1);
                }
                int main() {
                    Node* root = nullptr;
                    for (int x : {50, 20, 70, 20, 10}) {
                        Node *a, *b;
                        split(root, x, a, b);
                        root = merge(merge(a, new Node(x)), b);
                    }
                    cout << kth(root, 1) << " " << kth(root, 3) << " " << kth(root, 5) << " ";
                    Node *a, *b;
                    split(root, 30, a, b);
                    cout << sz(a) << " " << sz(b) << "\\n";
                }
                """, ["10 20 70 3 2", "10 20 50 3 2", "10 50 70 2 3", "10 20 70 2 3"], 0,
                    "Sorted, the keys are 10 20 20 50 70; three of them are below 30."),
            concept("Why does a treap need random priorities?",
                    ["They make its shape a random BST with expected O(log n) depth regardless of input order", "To break ties between equal keys",
                     "To make merge O(1)", "They aren't needed; any priorities work"], 0,
                    "The data can be adversarial; the priorities can't, so the balance doesn't depend on the input."),
            concept("In an implicit treap, what decides an element's position?",
                    ["The sizes of the subtrees to its left along the root-to-node path", "Its stored key", "Its priority", "Insertion time"], 0,
                    "There are no keys: the in-order rank, computed from subtree sizes, is the index."),
            concept("What does merge(a, b) require of its inputs?",
                    ["Every element of a comes before every element of b in order", "a and b have equal size",
                     "a's root has a higher priority", "Nothing"], 0,
                    "Merge only interleaves by priority; it never compares keys, so the order must already be right."),
            review("An AI wrote a treap insert. On sorted input of 2·10⁵ keys it crashes with a stack overflow. Why?", """
                struct Node {
                    int key, pri, sz;
                    Node *l = nullptr, *r = nullptr;
                    Node(int k) : key(k), pri(k), sz(1) {}
                };
                """, ["Line 4: priority = key makes sorted input a chain of depth n; use a random priority",
                      "Line 3: the pointers must not have default values", "Line 4: sz must start at 0", "Nothing is wrong"], 0,
                   "With priorities increasing along the keys, the tree degenerates into a list and recursion goes n deep."),
            review("An AI's implicit treap reverses ranges correctly once, then later answers come out scrambled. What's missing?", """
                void split(Node* t, int k, Node*& a, Node*& b) {
                    if (!t) { a = b = nullptr; return; }
                    if (sz(t->l) < k) { split(t->r, k - sz(t->l) - 1, t->r, b); a = t; }
                    else { split(t->l, k, a, t->l); b = t; }
                    pull(t);
                }
                """, ["It never calls push(t), so a pending reverse hasn't swapped the children it reads", "Line 3: should be k - sz(t->l)",
                      "Line 5: pull must come before the recursion", "Nothing is wrong"], 0,
                   "With a pending flip, the left subtree is really the right one. Push before reading children, in split and merge."),
            scenario("A music app keeps a 2·10⁵-song playlist and gets 2·10⁵ commands: 'move songs l..r to the front' and 'reverse songs l..r'. Which structure?",
                     ["An implicit treap with a lazy reverse flag", "A std::vector with rotate and reverse",
                      "A segment tree", "A Fenwick tree"], 0,
                     "Each command is a few splits and merges, O(log n) expected; vector operations would be O(n) each."),
            scenario("You only need 'insert a score' and 'what's the k-th smallest score?'. A teammate starts coding a treap. Your advice?",
                     ["Use pbds ordered_set (with pairs for duplicates): far less code", "A treap is the only option",
                      "Use a sparse table", "Use a monotonic stack"], 0,
                     "Order statistics on a dynamic set are built into pbds; save the treap for sequence-shaped problems."),
            fill("Fill in how many elements split still needs from the right subtree (prints `1 2 6 5 4 3 7 8`).", _treap("____"),
                 ["k - sz(t->l) - 1", "k - sz(t->l)", "sz(t->l)", "k + 1"], 0,
                 "The left subtree and the root already went to `a`: that's sz(left) + 1 elements.", expect="1 2 6 5 4 3 7 8"),
            order("Put the steps of reversing a[l..r] in an implicit treap in order (prints them).", [
                "vector<string> s;",
                "s.push_back(\"split off the first l\");",
                "s.push_back(\"split the next r - l + 1\");",
                "s.push_back(\"flip the middle's rev flag\");",
                "s.push_back(\"merge left and middle\");",
                "s.push_back(\"merge with the right part\");",
                "for (size_t i = 0; i < s.size(); i++) cout << s[i] << (i + 1 < s.size() ? \"; \" : \"\\n\");",
            ], "Cut out the range, tag it, and glue the three pieces back in their original order.",
                expect="split off the first l; split the next r - l + 1; flip the middle's rev flag; merge left and middle; merge with the right part"),
        ],
        hook=hook(
            "An implicit treap is a train you can uncouple anywhere: unhook coaches 3 to 6, turn that block around on a turntable, and couple everything back. The coaches don't carry numbers; a coach's number is just how many coaches sit before it.",
            "Random priorities, split and merge, size is position, push before you touch.",
        ),
    ),
]

MEDIA = {
    "cp-ds-prefix-sparse": [
        diagram(
            "A sparse-table query from two blocks",
            "For a[1..6] the length is 6, so k = 2 and the blocks have length 4. They overlap on a[3..4], which is harmless for min, max and gcd but would double-count a sum.",
            [
                box("q", "query a[1..6]", 0, 1, "k = __lg(6) = 2", "name"),
                box("b1", "st[2][1]", 2, 0, "min of a[1..4]", "object"),
                box("ov", "overlap a[3..4]", 2, 1, "counted twice", "muted"),
                box("b2", "st[2][3]", 2, 2, "min of a[3..6]", "object"),
                box("ans", "min of both", 4, 1, "O(1) answer", "accent"),
            ],
            [arrow("q", "b1"), arrow("q", "b2"), arrow("b1", "ans"), arrow("b2", "ans"),
             arrow("b1", "ov", dashed=True), arrow("b2", "ov", dashed=True)],
        ),
    ],
    "cp-ds-fenwick": [
        diagram(
            "The cells a Fenwick tree visits",
            "A prefix query strips the lowest set bit (13 → 12 → 8 → 0). An update adds it (5 → 6 → 8 → 16). Both touch at most log n cells.",
            [
                box("q", "sum(13)", 0, 0, "prefix query", "name"),
                box("t13", "t[13]", 1, 0, "a[13]", "object"),
                box("t12", "t[12]", 2, 0, "a[9..12]", "object"),
                box("t8", "t[8]", 3, 0, "a[1..8]", "object"),
                box("stop", "i = 0", 4, 0, "stop", "muted"),
                box("u", "add(5, v)", 0, 2, "point update", "name"),
                box("t5", "t[5]", 1, 2, "a[5]", "object"),
                box("t6", "t[6]", 2, 2, "a[5..6]", "object"),
                box("t8b", "t[8]", 3, 2, "a[1..8]", "object"),
                box("t16", "t[16]", 4, 2, "a[1..16]", "accent"),
            ],
            [arrow("q", "t13"), arrow("t13", "t12", "-1"), arrow("t12", "t8", "-4"), arrow("t8", "stop", "-8"),
             arrow("u", "t5"), arrow("t5", "t6", "+1"), arrow("t6", "t8b", "+2"), arrow("t8b", "t16", "+8")],
        ),
    ],
    "cp-ds-segment-tree": [
        diagram(
            "Nodes used by a range query",
            "Over a[0..7], the query [1, 6] combines four highlighted nodes: one or two per level, never more than about four.",
            [
                box("root", "[0, 7]", 2, 0, "root", "name"),
                box("L", "[0, 3]", 1, 1, "partly inside", "plain"),
                box("R", "[4, 7]", 3, 1, "partly inside", "plain"),
                box("LL", "[0, 1]", 0, 2, "partly inside", "plain"),
                box("LR", "[2, 3]", 1, 2, "fully inside: use", "accent"),
                box("RL", "[4, 5]", 3, 2, "fully inside: use", "accent"),
                box("RR", "[6, 7]", 4, 2, "partly inside", "plain"),
                box("a1", "a[1]", 0, 3, "leaf: use", "accent"),
                box("a6", "a[6]", 4, 3, "leaf: use", "accent"),
            ],
            [arrow("root", "L"), arrow("root", "R"), arrow("L", "LL"), arrow("L", "LR"), arrow("R", "RL"), arrow("R", "RR"),
             arrow("LL", "a1"), arrow("RR", "a6")],
        ),
    ],
    "cp-ds-lazy": [
        diagram(
            "Push down, pull up",
            "A node fully inside an update keeps a tag. The tag moves to the children only when a later call needs to go below that node; values are recomputed on the way back up.",
            [
                box("p", "node [0, 7]", 2, 0, "sum += 8x, tag = x", "name"),
                box("push", "push(v)", 1, 1, "before recursing", "plain"),
                box("pull", "pull(v)", 3, 1, "after recursing", "plain"),
                box("l", "child [0, 3]", 0, 2, "sum += 4x, tag += x", "object"),
                box("r", "child [4, 7]", 2, 2, "sum += 4x, tag += x", "object"),
                box("done", "parent sum", 4, 2, "= left + right", "accent"),
            ],
            [arrow("p", "push"), arrow("push", "l"), arrow("push", "r"), arrow("l", "pull", dashed=True),
             arrow("r", "pull", dashed=True), arrow("pull", "done")],
        ),
    ],
    "cp-ds-dsu": [
        diagram(
            "Path compression",
            "find(4) on a chain walks to the root once and re-points every node it passed straight at the root, so the next find is one step.",
            [
                box("n4", "4", 0, 0, "find(4) starts", "name"),
                box("n3", "3", 0, 1, None, "object"),
                box("n2", "2", 0, 2, None, "object"),
                box("n1", "1", 0, 3, None, "object"),
                box("n0", "0", 0, 4, "root", "accent"),
                box("r", "0", 3, 0, "root after find", "accent"),
                box("c1", "1", 1, 2, None, "object"),
                box("c2", "2", 2, 2, None, "object"),
                box("c3", "3", 3, 2, None, "object"),
                box("c4", "4", 4, 2, None, "object"),
            ],
            [arrow("n4", "n3"), arrow("n3", "n2"), arrow("n2", "n1"), arrow("n1", "n0"),
             arrow("c1", "r"), arrow("c2", "r"), arrow("c3", "r"), arrow("c4", "r")],
        ),
    ],
    "cp-ds-monotonic": [
        diagram(
            "Previous smaller element for a[6] = 2",
            "On a = 3 1 4 1 5 9 2 6 the stack holds indices 3, 4, 5. The values 9 and 5 can never be anyone's previous smaller element again, so they're popped; index 3 stays and is the answer.",
            [
                box("cur", "a[6] = 2", 0, 1, "current element", "name"),
                box("s5", "a[5] = 9", 2, 0, "9 ≥ 2: pop", "muted"),
                box("s4", "a[4] = 5", 2, 1, "5 ≥ 2: pop", "muted"),
                box("s3", "a[3] = 1", 2, 2, "1 < 2: answer", "accent"),
                box("push", "push 6", 4, 1, "stack: 3, 6", "object"),
            ],
            [arrow("cur", "s5"), arrow("cur", "s4"), arrow("cur", "s3"), arrow("s3", "push")],
        ),
    ],
    "cp-ds-treap": [
        diagram(
            "Reversing a range with split and merge",
            "Split 1..8 into the first two, the next four and the rest; flip the middle's lazy flag; merge the three pieces back in order.",
            [
                box("all", "1 2 3 4 5 6 7 8", 0, 1, "implicit treap", "name"),
                box("a", "1 2", 1, 0, "split(root, 2)", "object"),
                box("b", "3 4 5 6", 1, 1, "split(rest, 4)", "object"),
                box("c", "7 8", 1, 2, "the rest", "object"),
                box("bf", "6 5 4 3", 2, 1, "rev flag flipped", "accent"),
                box("ab", "1 2 6 5 4 3", 3, 0, "merge(a, b)", "plain"),
                box("out", "1 2 6 5 4 3 7 8", 4, 1, "merge(ab, c)", "accent"),
            ],
            [arrow("all", "a"), arrow("all", "b"), arrow("all", "c"), arrow("b", "bf"), arrow("a", "ab"),
             arrow("bf", "ab"), arrow("ab", "out"), arrow("c", "out")],
        ),
    ],
}

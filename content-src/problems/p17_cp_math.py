"""Number theory and counting for contests (cp track)."""
from __future__ import annotations

import math
import random

from plib import code, md, problem

JAVA_READ = r"""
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


def _java(body: str) -> str:
    """Java programs share one small token reader, put where the body has the //READER line."""
    reader = "".join(("    " + ln if ln.strip() else ln) for ln in code(JAVA_READ).splitlines(True))
    return code(body).replace("    //READER\n", reader)


def _lines(rows) -> str:
    return "\n".join(" ".join(map(str, r)) for r in rows)


# ---------------------------------------------------------------- big inputs (fixed seeds)

def _many_numbers(seed: int, q: int, lo: int, hi: int, extra=()):
    def make():
        rnd = random.Random(seed)
        xs = list(extra) + [rnd.randint(lo, hi) for _ in range(q - len(extra))]
        return [f"{q}\n" + " ".join(map(str, xs))]
    return make


def _ncr_big():
    rnd = random.Random(104)
    rows = [(10**6, 500000), (10**6, 0), (10**6, 10**6), (999999, 1000000)]
    while len(rows) < 20000:
        n = rnd.randint(0, 10**6)
        rows.append((n, rnd.randint(0, n + 3)))
    return [f"{len(rows)}\n" + _lines(rows)]


def _dioph_big():
    rnd = random.Random(106)
    rows = []
    for i in range(5000):
        g = rnd.choice([1, 1, 2, 6, 1000, 999983])
        a = max(1, rnd.randint(1, 10**9) // g * g)
        b = max(1, rnd.randint(1, 10**9) // g * g)
        c = rnd.randint(-10**18, 10**18)
        if i % 2:
            c = c // g * g
        rows.append((a, b, c))
    return [f"{len(rows)}\n" + _lines(rows)]


def _runs_big():
    rnd = random.Random(107)
    ns = [10**18, 10**18 - 1, 0, 1] + [rnd.randint(0, 10**18) for _ in range(496)]
    return [f"{len(ns)}\n" + "\n".join(map(str, ns))]


def _grid_big():
    rnd = random.Random(108)
    rows = [(500000, 500000, 250000, 250000), (500000, 500000, 1, 0), (500000, 0, 7, 0)]
    while len(rows) < 10000:
        a, b = rnd.randint(0, 500000), rnd.randint(0, 500000)
        x, y = rnd.randint(0, a + 2), rnd.randint(0, b + 2)
        if (x, y) in ((0, 0), (a, b)):
            continue
        rows.append((a, b, x, y))
    return [f"{len(rows)}\n" + _lines(rows)]


def _crt_big():
    rnd = random.Random(109)
    rows = []
    for i in range(5000):
        g = rnd.randint(1, 10**6)
        u, v = rnd.randint(1, 10**6), rnd.randint(1, 10**6)
        m1, m2 = g * u, g * v
        if i % 2:
            x = rnd.randrange(m1 // math.gcd(m1, m2) * m2)
            a1, a2 = x % m1, x % m2
        else:
            a1, a2 = rnd.randrange(m1), rnd.randrange(m2)
        rows.append((a1, m1, a2, m2))
    return [f"{len(rows)}\n" + _lines(rows)]


PROBLEMS = [
    # ------------------------------------------------------------------ smallest prime factor
    problem(
        id="ticket-numbers-prime-breakdown",
        title="Break many numbers into primes",
        difficulty="easy",
        track="cp",
        patterns=["math", "sieve"],
        related=["cp-math-primes"],
        statement="""
            A lottery office prints `q` ticket numbers and, for an audit, needs each one written as a product of
            primes. Trial division on every ticket is too slow when there are many of them.

            For each number, print its prime factors in **non-decreasing order, with repetition** (so `12` becomes
            `2 2 3`).
        """,
        input_format="The first line has `q`. The second line has `q` integers.",
        output_format="For each number, print its prime factors separated by spaces, one number per line.",
        constraints=["1 ≤ q ≤ 4·10^4", "2 ≤ each number ≤ 10^6"],
        hints=[
            "All numbers are at most 10^6. Could you do some work once, up front, for every value up to that limit?",
            "If you knew the smallest prime that divides `x`, you could divide it out and repeat with what's left.",
            "Sieve the smallest prime factor `spf[x]` for every `x` up to the maximum. Then factorising is just `while x > 1: p = spf[x]; x //= p`.",
        ],
        approach="""
            Precompute `spf[x]`, the **smallest prime factor** of every `x` up to the largest query, with a sieve:
            for each prime `p` (a number nobody has marked yet), walk its multiples and set `spf[j] = p` wherever
            `j` has no factor yet. This takes O(M log log M) for `M = 10^6`.

            Now a query is fast: while `x > 1`, output `p = spf[x]` and replace `x` by `x / p`. Each step at least
            halves `x`, so a number has at most ~20 prime factors and each query is **O(log x)**. Factors come out
            in non-decreasing order automatically, because we always remove the smallest remaining prime.

            In Python, assign whole slices: process primes `p ≤ √M` from **largest to smallest** and write
            `spf[p*p::p] = [p] * count`; smaller primes overwrite later, so every composite ends with its smallest
            prime. That runs in C speed.

            Trap: trial division up to `√x` per query is about 1000 steps each; fine once, but it's the sieve that
            scales to many queries and to other tasks (divisor counts, totients) on the same table.
        """,
        complexity="O(M log log M) sieve + O(log x) per query",
        starter={
            "python": r"""
                import sys


                def factorise_all(xs: list[int]) -> list[list[int]]:
                    # Return, for each x, its prime factors in non-decreasing order with repetition.
                    return [[] for _ in xs]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    xs = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(" ".join(map(str, f)) for f in factorise_all(xs)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                // Return, for each x, its prime factors in non-decreasing order with repetition.
                vector<vector<int>> factoriseAll(const vector<int>& xs) {
                    return vector<vector<int>>(xs.size());
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> xs(q);
                    for (auto& x : xs) cin >> x;
                    string out;
                    for (auto& f : factoriseAll(xs)) {
                        for (size_t i = 0; i < f.size(); i++) out += (i ? " " : "") + to_string(f[i]);
                        out += '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return, for each x, its prime factors in non-decreasing order with repetition.
                    static List<List<Integer>> factoriseAll(int[] xs) {
                        List<List<Integer>> res = new ArrayList<>();
                        for (int x : xs) res.add(new ArrayList<>());
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] xs = new int[q];
                        for (int i = 0; i < q; i++) xs[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (List<Integer> f : factoriseAll(xs)) {
                            for (int i = 0; i < f.size(); i++) sb.append(i > 0 ? " " : "").append(f.get(i));
                            sb.append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from math import isqrt


                def factorise_all(xs: list[int]) -> list[list[int]]:
                    m = max(xs)
                    spf = list(range(m + 1))
                    r = isqrt(m)
                    is_small_prime = [True] * (r + 1)
                    primes = []
                    for p in range(2, r + 1):
                        if is_small_prime[p]:
                            primes.append(p)
                            for k in range(p * p, r + 1, p):
                                is_small_prime[k] = False
                    for p in reversed(primes):  # smaller primes overwrite last
                        spf[p * p :: p] = [p] * len(range(p * p, m + 1, p))
                    res = []
                    for x in xs:
                        f = []
                        while x > 1:
                            p = spf[x]
                            f.append(p)
                            x //= p
                        res.append(f)
                    return res


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    xs = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(" ".join(map(str, f)) for f in factorise_all(xs)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                vector<vector<int>> factoriseAll(const vector<int>& xs) {
                    int m = *max_element(xs.begin(), xs.end());
                    vector<int> spf(m + 1, 0);
                    for (int i = 2; i <= m; i++)
                        if (!spf[i])
                            for (int j = i; j <= m; j += i)
                                if (!spf[j]) spf[j] = i;
                    vector<vector<int>> res;
                    res.reserve(xs.size());
                    for (int x : xs) {
                        vector<int> f;
                        while (x > 1) {
                            f.push_back(spf[x]);
                            x /= spf[x];
                        }
                        res.push_back(move(f));
                    }
                    return res;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> xs(q);
                    for (auto& x : xs) cin >> x;
                    string out;
                    for (auto& f : factoriseAll(xs)) {
                        for (size_t i = 0; i < f.size(); i++) out += (i ? " " : "") + to_string(f[i]);
                        out += '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static List<List<Integer>> factoriseAll(int[] xs) {
                        int m = 0;
                        for (int x : xs) m = Math.max(m, x);
                        int[] spf = new int[m + 1];
                        for (int i = 2; i <= m; i++)
                            if (spf[i] == 0)
                                for (int j = i; j <= m; j += i)
                                    if (spf[j] == 0) spf[j] = i;
                        List<List<Integer>> res = new ArrayList<>();
                        for (int x : xs) {
                            List<Integer> f = new ArrayList<>();
                            while (x > 1) {
                                f.add(spf[x]);
                                x /= spf[x];
                            }
                            res.add(f);
                        }
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] xs = new int[q];
                        for (int i = 0; i < q; i++) xs[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (List<Integer> f : factoriseAll(xs)) {
                            for (int i = 0; i < f.size(); i++) sb.append(i > 0 ? " " : "").append(f.get(i));
                            sb.append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "4\n12 97 360 1001",
            "3\n2 4 1024",
            "1\n2",
            "1\n3",
            "5\n999983 999999 1000000 524288 720720",
            "6\n6 6 6 9 25 49",
            "4\n30030 510510 4 8",
            "3\n997 994009 999962",
        ],
        big=_many_numbers(101, 40000, 2, 10**6, extra=(10**6, 999983, 2)),
    ),
    # ------------------------------------------------------------------ Euler's totient
    problem(
        id="gear-teeth-coprime-count",
        title="Coprime positions on a gear",
        difficulty="easy",
        track="cp",
        patterns=["math", "sieve"],
        related=["cp-math-advanced-nt", "cp-math-primes"],
        statement="""
            A gear has `n` teeth numbered `1` to `n`. A marker that starts on tooth `n` and jumps `k` teeth at a
            time visits **every** tooth exactly when `gcd(k, n) = 1`. For each of `q` gears, count how many jump
            sizes `k` with `1 ≤ k ≤ n` do that.

            In other words, print Euler's totient `φ(n)`: how many of `1..n` share no common factor with `n`.
        """,
        input_format="The first line has `q`. The second line has `q` integers `n`.",
        output_format="Print `φ(n)` for each `n`, one per line.",
        constraints=["1 ≤ q ≤ 4·10^4", "1 ≤ n ≤ 10^6"],
        hints=[
            "For a prime `p`, exactly one in every `p` numbers is a multiple of `p`. What fraction of `1..n` survives that one prime?",
            "The formula is `φ(n) = n · Π (1 - 1/p)` over the **distinct** primes `p` dividing `n`. Note `φ(1) = 1`.",
            "Either factorise each `n` with a smallest-prime-factor sieve, or sieve `φ` itself: start with `phi[i] = i` and, for each prime `p`, do `phi[j] -= phi[j] / p` on its multiples.",
        ],
        approach="""
            Euler's product formula says `φ(n) = n · Π (1 − 1/p)` over the distinct primes dividing `n`: each prime
            removes its share of the numbers that are multiples of it, and the multiplicative structure takes care
            of overlaps. Do it in integers as `result = result / p * (p − 1)` so nothing becomes fractional.

            With many queries up to 10^6, precompute once. Two clean options:

            - **Totient sieve:** `phi[i] = i` for all `i`; for every `p` that still has `phi[p] == p` (a prime), run
              over its multiples `j` and do `phi[j] -= phi[j] / p`. After all primes, `phi[n]` is the answer.
              O(M log log M).
            - **Smallest-prime-factor sieve**, then factorise each query in O(log n) and apply the formula once per
              distinct prime.

            Each query is then O(1) or O(log n).

            Traps: applying `(1 − 1/p)` once per prime **factor with repetition** instead of once per distinct
            prime (12 = 2·2·3 must use 2 only once), and forgetting `φ(1) = 1`.
        """,
        complexity="O(M log log M) precompute, O(1) or O(log n) per query",
        starter={
            "python": r"""
                import sys


                def totients(ns: list[int]) -> list[int]:
                    # Return phi(n) for each n.
                    return [0] * len(ns)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    ns = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(map(str, totients(ns))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                // Return phi(n) for each n.
                vector<int> totients(const vector<int>& ns) {
                    return vector<int>(ns.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> ns(q);
                    for (auto& n : ns) cin >> n;
                    string out;
                    for (int v : totients(ns)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return phi(n) for each n.
                    static int[] totients(int[] ns) {
                        return new int[ns.length];
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q];
                        for (int i = 0; i < q; i++) ns[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int v : totients(ns)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from math import isqrt


                def totients(ns: list[int]) -> list[int]:
                    m = max(ns)
                    spf = list(range(m + 1))
                    r = isqrt(m)
                    small = [True] * (r + 1)
                    primes = []
                    for p in range(2, r + 1):
                        if small[p]:
                            primes.append(p)
                            for k in range(p * p, r + 1, p):
                                small[k] = False
                    for p in reversed(primes):
                        spf[p * p :: p] = [p] * len(range(p * p, m + 1, p))
                    res = []
                    for n in ns:
                        phi, x = n, n
                        while x > 1:
                            p = spf[x]
                            phi = phi // p * (p - 1)
                            while x % p == 0:
                                x //= p
                        res.append(phi)
                    return res


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    ns = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(map(str, totients(ns))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                vector<int> totients(const vector<int>& ns) {
                    int m = *max_element(ns.begin(), ns.end());
                    vector<int> phi(m + 1);
                    iota(phi.begin(), phi.end(), 0);
                    for (int p = 2; p <= m; p++)
                        if (phi[p] == p)  // untouched, so p is prime
                            for (int j = p; j <= m; j += p) phi[j] -= phi[j] / p;
                    vector<int> res;
                    res.reserve(ns.size());
                    for (int n : ns) res.push_back(phi[n]);
                    return res;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> ns(q);
                    for (auto& n : ns) cin >> n;
                    string out;
                    for (int v : totients(ns)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[] totients(int[] ns) {
                        int m = 0;
                        for (int n : ns) m = Math.max(m, n);
                        int[] phi = new int[m + 1];
                        for (int i = 0; i <= m; i++) phi[i] = i;
                        for (int p = 2; p <= m; p++)
                            if (phi[p] == p)  // untouched, so p is prime
                                for (int j = p; j <= m; j += p) phi[j] -= phi[j] / p;
                        int[] res = new int[ns.length];
                        for (int i = 0; i < ns.length; i++) res[i] = phi[ns[i]];
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q];
                        for (int i = 0; i < q; i++) ns[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int v : totients(ns)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "4\n12 7 9 10",
            "3\n1 2 36",
            "1\n1",
            "5\n999983 1000000 720720 999999 65536",
            "6\n4 4 6 8 15 16",
            "3\n30030 49 100",
            "2\n3 5",
            "4\n510510 362880 1024 343",
        ],
        big=_many_numbers(102, 40000, 1, 10**6, extra=(10**6, 1, 999983)),
    ),
    # ------------------------------------------------------------------ inclusion-exclusion
    problem(
        id="seat-numbers-divisible-by-lucky-primes",
        title="Seats divisible by any lucky prime",
        difficulty="easy",
        track="cp",
        patterns=["math", "bitmask", "inclusion-exclusion"],
        related=["cp-math-combinatorics", "cp-impl-brute"],
        statement="""
            A stadium has seats numbered `1` to `N`. The organisers picked `k` different **lucky primes**, and every
            seat whose number is divisible by **at least one** of them gets a free snack.

            How many seats get a snack? `N` can be as large as 10^18, so you can't check seats one by one.
        """,
        input_format="The first line has `N` and `k`. The second line has the `k` distinct primes.",
        output_format="Print the number of seats in `1..N` divisible by at least one lucky prime.",
        constraints=["1 ≤ N ≤ 10^18", "1 ≤ k ≤ 15", "each prime is below 100, all distinct"],
        hints=[
            "Count multiples of each prime separately: `N / p`. Which seats did you count twice?",
            "Add counts for single primes, subtract for pairs, add for triples... For a set of primes, the seats divisible by all of them are the multiples of their product.",
            "Loop over all `2^k - 1` non-empty subsets. Odd size adds `N / product`, even size subtracts it. Stop multiplying as soon as the product exceeds `N` (its count is 0), which also avoids overflow.",
        ],
        approach="""
            This is the **inclusion–exclusion principle**. Let `A_p` be the seats divisible by `p`. We want the size
            of their union:

            `|∪ A_p| = Σ|A_p| − Σ|A_p ∩ A_q| + Σ|A_p ∩ A_q ∩ A_r| − ...`

            For distinct primes, a seat is divisible by every prime in a set `S` exactly when it is divisible by
            their product, so `|∩_{p∈S} A_p| = ⌊N / Π S⌋`. Enumerate every non-empty subset with a bitmask, compute
            its product, and add `⌊N / product⌋` if `|S|` is odd or subtract it if `|S|` is even.

            There are `2^k − 1 ≤ 32767` subsets with up to `k` multiplications each: about half a million steps,
            instantly fast.

            The trap is **overflow**: the product of 15 primes below 100 is far beyond 64 bits. The moment the
            running product exceeds `N` the term is zero, so break out of that subset; check `product > N / p`
            *before* multiplying in C++ and Java.
        """,
        complexity="O(2^k · k)",
        starter={
            "python": r"""
                import sys


                def count_lucky(n: int, primes: list[int]) -> int:
                    # Return how many of 1..n are divisible by at least one prime in primes.
                    return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    primes = [int(v) for v in data[2 : 2 + k]]
                    print(count_lucky(n, primes))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                // Return how many of 1..n are divisible by at least one prime in primes.
                long long countLucky(long long n, const vector<long long>& primes) {
                    return 0;
                }

                int main() {
                    long long n;
                    int k;
                    cin >> n >> k;
                    vector<long long> primes(k);
                    for (auto& p : primes) cin >> p;
                    cout << countLucky(n, primes) << '\n';
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return how many of 1..n are divisible by at least one prime in primes.
                    static long countLucky(long n, long[] primes) {
                        return 0;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        long n = nextLong();
                        int k = nextInt();
                        long[] primes = new long[k];
                        for (int i = 0; i < k; i++) primes[i] = nextLong();
                        System.out.println(countLucky(n, primes));
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                def count_lucky(n: int, primes: list[int]) -> int:
                    k = len(primes)
                    total = 0
                    for mask in range(1, 1 << k):
                        prod, size = 1, 0
                        for i in range(k):
                            if mask >> i & 1:
                                prod *= primes[i]
                                size += 1
                                if prod > n:
                                    break
                        if prod <= n:
                            total += n // prod if size % 2 else -(n // prod)
                    return total


                def main() -> None:
                    data = sys.stdin.read().split()
                    n, k = int(data[0]), int(data[1])
                    primes = [int(v) for v in data[2 : 2 + k]]
                    print(count_lucky(n, primes))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                long long countLucky(long long n, const vector<long long>& primes) {
                    int k = primes.size();
                    long long total = 0;
                    for (int mask = 1; mask < (1 << k); mask++) {
                        long long prod = 1;
                        bool fits = true;
                        for (int i = 0; i < k && fits; i++)
                            if (mask >> i & 1) {
                                if (prod > n / primes[i]) fits = false;
                                else prod *= primes[i];
                            }
                        if (!fits) continue;
                        if (__builtin_popcount(mask) & 1) total += n / prod;
                        else total -= n / prod;
                    }
                    return total;
                }

                int main() {
                    long long n;
                    int k;
                    cin >> n >> k;
                    vector<long long> primes(k);
                    for (auto& p : primes) cin >> p;
                    cout << countLucky(n, primes) << '\n';
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long countLucky(long n, long[] primes) {
                        int k = primes.length;
                        long total = 0;
                        for (int mask = 1; mask < (1 << k); mask++) {
                            long prod = 1;
                            boolean fits = true;
                            for (int i = 0; i < k && fits; i++)
                                if ((mask >> i & 1) == 1) {
                                    if (prod > n / primes[i]) fits = false;
                                    else prod *= primes[i];
                                }
                            if (!fits) continue;
                            if ((Integer.bitCount(mask) & 1) == 1) total += n / prod;
                            else total -= n / prod;
                        }
                        return total;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        long n = nextLong();
                        int k = nextInt();
                        long[] primes = new long[k];
                        for (int i = 0; i < k; i++) primes[i] = nextLong();
                        System.out.println(countLucky(n, primes));
                    }
                }
            """),
        },
        tests=[
            "30 2\n2 3",
            "100 3\n3 5 7",
            "1 1\n2",
            "1 1\n97",
            "97 1\n97",
            "1000000000000000000 15\n2 3 5 7 11 13 17 19 23 29 31 37 41 43 47",
            "1000000000000000000 15\n53 59 61 67 71 73 79 83 89 97 2 3 5 7 11",
            "999999999999999999 4\n97 89 83 79",
            "123456789 5\n2 7 13 29 31",
            "10 1\n11",
        ],
    ),
    # ------------------------------------------------------------------ nCr mod p, many queries
    problem(
        id="selection-camp-choose-mod",
        title="Ways to pick a squad, many times over",
        difficulty="medium",
        track="cp",
        patterns=["math", "combinatorics", "modular-arithmetic"],
        related=["cp-math-modular", "cp-math-combinatorics"],
        statement="""
            A state cricket association runs many selection camps. At a camp with `n` players, the selectors must
            pick a squad of exactly `r` of them (order doesn't matter).

            For each of `q` camps, print the number of possible squads, `C(n, r)`, **modulo 1 000 000 007**. If
            `r > n`, the answer is `0`.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has `n` and `r`.",
        output_format="Print each answer on its own line.",
        constraints=["1 ≤ q ≤ 2·10^4", "0 ≤ n ≤ 10^6", "0 ≤ r ≤ 10^6"],
        hints=[
            "`C(n, r) = n! / (r! · (n − r)!)`. Factorials mod a prime are easy to precompute, but you can't just divide under a modulus.",
            "Division by `a` modulo a prime `p` means multiplying by `a^(p−2) mod p` (Fermat's little theorem).",
            "Precompute `fact[i]` and `inv_fact[i]` up to 10^6 once. Get `inv_fact[max]` with one power, then go down: `inv_fact[i − 1] = inv_fact[i] · i`. Each query is then two multiplications.",
        ],
        approach="""
            Write `C(n, r) = n! · (r!)^{−1} · ((n − r)!)^{−1}` modulo the prime `p = 10^9 + 7`.

            1. Precompute `fact[i] = i! mod p` for `i` up to the largest `n` (one pass).
            2. Compute `inv_fact[N] = fact[N]^{p−2} mod p` with fast exponentiation. By **Fermat's little
               theorem** `a^{p−1} ≡ 1`, so `a^{p−2}` is the inverse of `a` for any `a` not divisible by `p`. Since
               `N < p`, no factorial here is divisible by `p`.
            3. Walk down: `inv_fact[i − 1] = inv_fact[i] · i`, because `1/(i−1)! = i / i!`. That's O(N) total
               instead of one power per value.

            A query is then `fact[n] · inv_fact[r] · inv_fact[n − r]`, two modular multiplications, or `0` when
            `r > n`.

            Total time is **O(N + log p + q)**. Traps: overflowing 64 bits by multiplying three residues before
            taking `mod` (reduce after every multiplication), recomputing the inverse with a power on every query
            (fine for a few, slow for many), and forgetting the `r > n` case.
        """,
        complexity="O(N + q) after an O(log p) power",
        starter={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def squads(queries: list[tuple[int, int]]) -> list[int]:
                    # Return C(n, r) mod MOD for each (n, r), or 0 if r > n.
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    queries = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(q)]
                    print("\n".join(map(str, squads(queries))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                // Return C(n, r) mod MOD for each (n, r), or 0 if r > n.
                vector<long long> squads(const vector<pair<int, int>>& queries) {
                    return vector<long long>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<pair<int, int>> queries(q);
                    for (auto& [n, r] : queries) cin >> n >> r;
                    string out;
                    for (long long v : squads(queries)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    // Return C(n, r) mod MOD for each (n, r), or 0 if r > n.
                    static long[] squads(int[] ns, int[] rs) {
                        return new long[ns.length];
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q], rs = new int[q];
                        for (int i = 0; i < q; i++) {
                            ns[i] = nextInt();
                            rs[i] = nextInt();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : squads(ns, rs)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def squads(queries: list[tuple[int, int]]) -> list[int]:
                    m = max(n for n, _ in queries)
                    fact = [1] * (m + 1)
                    for i in range(1, m + 1):
                        fact[i] = fact[i - 1] * i % MOD
                    inv = [1] * (m + 1)
                    inv[m] = pow(fact[m], MOD - 2, MOD)
                    for i in range(m, 0, -1):
                        inv[i - 1] = inv[i] * i % MOD
                    return [0 if r > n else fact[n] * inv[r] % MOD * inv[n - r] % MOD for n, r in queries]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    queries = [(int(data[1 + 2 * i]), int(data[2 + 2 * i])) for i in range(q)]
                    print("\n".join(map(str, squads(queries))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                long long power(long long b, long long e) {
                    long long r = 1;
                    b %= MOD;
                    for (; e; e >>= 1, b = b * b % MOD)
                        if (e & 1) r = r * b % MOD;
                    return r;
                }

                vector<long long> squads(const vector<pair<int, int>>& queries) {
                    int m = 0;
                    for (auto& [n, r] : queries) m = max(m, n);
                    vector<long long> fact(m + 1, 1), inv(m + 1, 1);
                    for (int i = 1; i <= m; i++) fact[i] = fact[i - 1] * i % MOD;
                    inv[m] = power(fact[m], MOD - 2);
                    for (int i = m; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
                    vector<long long> res;
                    res.reserve(queries.size());
                    for (auto& [n, r] : queries) res.push_back(r > n ? 0 : fact[n] * inv[r] % MOD * inv[n - r] % MOD);
                    return res;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<pair<int, int>> queries(q);
                    for (auto& [n, r] : queries) cin >> n >> r;
                    string out;
                    for (long long v : squads(queries)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    static long power(long b, long e) {
                        long r = 1;
                        b %= MOD;
                        for (; e > 0; e >>= 1, b = b * b % MOD)
                            if ((e & 1) == 1) r = r * b % MOD;
                        return r;
                    }

                    static long[] squads(int[] ns, int[] rs) {
                        int m = 0;
                        for (int n : ns) m = Math.max(m, n);
                        long[] fact = new long[m + 1], inv = new long[m + 1];
                        fact[0] = 1;
                        for (int i = 1; i <= m; i++) fact[i] = fact[i - 1] * i % MOD;
                        inv[m] = power(fact[m], MOD - 2);
                        for (int i = m; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
                        long[] res = new long[ns.length];
                        for (int i = 0; i < ns.length; i++) {
                            int n = ns[i], r = rs[i];
                            res[i] = r > n ? 0 : fact[n] * inv[r] % MOD * inv[n - r] % MOD;
                        }
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q], rs = new int[q];
                        for (int i = 0; i < q; i++) {
                            ns[i] = nextInt();
                            rs[i] = nextInt();
                        }
                        StringBuilder sb = new StringBuilder();
                        for (long v : squads(ns, rs)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "4\n5 2\n11 11\n15 4\n3 5",
            "3\n0 0\n1 0\n1 1",
            "1\n0 1",
            "3\n1000000 500000\n1000000 1\n1000000 999999",
            "4\n40 20\n60 30\n100 50\n200 100",
            "2\n7 0\n7 7",
            "3\n999999 1000000\n12 6\n13 6",
            "5\n20 3\n20 17\n50 25\n66 33\n2 1",
        ],
        big=_ncr_big,
    ),
    # ------------------------------------------------------------------ divisor counts up to 1e6
    problem(
        id="most-divisors-up-to-limit",
        title="The number with the most divisors",
        difficulty="medium",
        track="cp",
        patterns=["math", "sieve", "prefix-sums"],
        related=["cp-math-primes", "cp-ds-prefix-sparse"],
        statement="""
            A puzzle club asks: among the whole numbers from `1` to `N`, which one has the **most divisors**? If
            several tie, take the **smallest** of them. Answer `q` such questions.

            For each `N`, print that number and how many divisors it has.
        """,
        input_format="The first line has `q`. The second line has `q` integers `N`.",
        output_format="For each `N`, print the number and its divisor count, separated by a space, on its own line.",
        constraints=["1 ≤ q ≤ 4·10^4", "1 ≤ N ≤ 10^6"],
        hints=[
            "Answer every query from one table: if you knew `d(x)` (the divisor count) for all `x ≤ 10^6`, a running best would answer each `N`.",
            "If `x = p^a · m` with `p` not dividing `m`, then `d(x) = (a + 1) · d(m)`. With a smallest-prime-factor table you can build `d` in one left-to-right pass.",
            "Alternatively, every `i` divides `i, 2i, 3i, ...`: adding 1 at all those spots costs `M/1 + M/2 + ... ≈ M ln M`. Then keep `best[N]`, updating only on a strictly larger count so ties keep the smaller number.",
        ],
        approach="""
            Build `d[x]`, the number of divisors, for every `x` up to `M = max N`:

            - **Harmonic sieve:** for each `i`, add 1 to `d[i], d[2i], d[3i], ...`. The total work is
              `M(1 + 1/2 + 1/3 + ...) ≈ M ln M ≈ 1.4·10^7`, easy in C++ or Java.
            - **Multiplicative pass** (faster in Python): with a smallest-prime-factor table, let `p = spf[x]` and
              `m = x / p`. If `p` also divides `m`, then `x` has one more power of `p` than `m` and
              `d[x] = d[m] / (e[m] + 1) · (e[m] + 2)`, where `e` is the exponent of the smallest prime; otherwise
              `d[x] = 2·d[m]`. One pass, O(M).

            Then sweep `x = 1..M` keeping the best so far, replacing it only when `d[x]` is **strictly** larger, so
            ties keep the smaller number. Store the pair for every prefix; each query is an O(1) lookup.

            Overall **O(M log M)** or **O(M)**, plus O(1) per query. The common mistake is answering each query by
            counting divisors of every number up to `N` separately, which repeats the same work up to 40 000 times.
        """,
        complexity="O(M log M) or O(M) precompute, O(1) per query",
        starter={
            "python": r"""
                import sys


                def most_divisors(ns: list[int]) -> list[tuple[int, int]]:
                    # For each N, return (smallest x <= N with the most divisors, its divisor count).
                    return [(1, 1) for _ in ns]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    ns = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(f"{x} {c}" for x, c in most_divisors(ns)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                // For each N, return (smallest x <= N with the most divisors, its divisor count).
                vector<pair<int, int>> mostDivisors(const vector<int>& ns) {
                    return vector<pair<int, int>>(ns.size(), {1, 1});
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> ns(q);
                    for (auto& n : ns) cin >> n;
                    string out;
                    for (auto [x, c] : mostDivisors(ns)) out += to_string(x) + ' ' + to_string(c) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // For each N, return {smallest x <= N with the most divisors, its divisor count}.
                    static int[][] mostDivisors(int[] ns) {
                        int[][] res = new int[ns.length][];
                        for (int i = 0; i < ns.length; i++) res[i] = new int[] {1, 1};
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q];
                        for (int i = 0; i < q; i++) ns[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int[] r : mostDivisors(ns)) sb.append(r[0]).append(' ').append(r[1]).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from math import isqrt


                def most_divisors(ns: list[int]) -> list[tuple[int, int]]:
                    m = max(ns)
                    spf = list(range(m + 1))
                    r = isqrt(m)
                    small = [True] * (r + 1)
                    primes = []
                    for p in range(2, r + 1):
                        if small[p]:
                            primes.append(p)
                            for k in range(p * p, r + 1, p):
                                small[k] = False
                    for p in reversed(primes):
                        spf[p * p :: p] = [p] * len(range(p * p, m + 1, p))
                    d = [1] * (m + 1)  # divisor count
                    e = [0] * (m + 1)  # exponent of the smallest prime
                    best_x = [1] * (m + 1)
                    bx, bc = 1, 1
                    for x in range(2, m + 1):
                        p = spf[x]
                        y = x // p
                        if spf[y] == p:
                            e[x] = e[y] + 1
                            d[x] = d[y] // (e[y] + 1) * (e[x] + 1)
                        else:
                            e[x] = 1
                            d[x] = d[y] * 2
                        if d[x] > bc:
                            bx, bc = x, d[x]
                        best_x[x] = bx
                    return [(best_x[n], d[best_x[n]]) for n in ns]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    ns = [int(v) for v in data[1 : 1 + q]]
                    print("\n".join(f"{x} {c}" for x, c in most_divisors(ns)))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                vector<pair<int, int>> mostDivisors(const vector<int>& ns) {
                    int m = *max_element(ns.begin(), ns.end());
                    vector<int> d(m + 1, 0), bestX(m + 1, 1);
                    for (int i = 1; i <= m; i++)
                        for (int j = i; j <= m; j += i) d[j]++;
                    int bx = 1;
                    for (int x = 1; x <= m; x++) {
                        if (d[x] > d[bx]) bx = x;
                        bestX[x] = bx;
                    }
                    vector<pair<int, int>> res;
                    res.reserve(ns.size());
                    for (int n : ns) res.push_back({bestX[n], d[bestX[n]]});
                    return res;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<int> ns(q);
                    for (auto& n : ns) cin >> n;
                    string out;
                    for (auto [x, c] : mostDivisors(ns)) out += to_string(x) + ' ' + to_string(c) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int[][] mostDivisors(int[] ns) {
                        int m = 0;
                        for (int n : ns) m = Math.max(m, n);
                        int[] d = new int[m + 1], bestX = new int[m + 1];
                        for (int i = 1; i <= m; i++)
                            for (int j = i; j <= m; j += i) d[j]++;
                        int bx = 1;
                        for (int x = 1; x <= m; x++) {
                            if (d[x] > d[bx]) bx = x;
                            bestX[x] = bx;
                        }
                        int[][] res = new int[ns.length][];
                        for (int i = 0; i < ns.length; i++) res[i] = new int[] {bestX[ns[i]], d[bestX[ns[i]]]};
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[] ns = new int[q];
                        for (int i = 0; i < q; i++) ns[i] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int[] r : mostDivisors(ns)) sb.append(r[0]).append(' ').append(r[1]).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "3\n10 20 100",
            "3\n1 2 3",
            "1\n1",
            "4\n1000000 720719 720720 500000",
            "5\n5 6 11 12 13",
            "4\n59 60 61 999999",
            "3\n36 48 50",
            "2\n4 5",
        ],
        big=_many_numbers(105, 40000, 1, 10**6, extra=(10**6, 1)),
    ),
    # ------------------------------------------------------------------ extended Euclid
    problem(
        id="balance-scale-weights-equation",
        title="Balance a scale with two kinds of weights",
        difficulty="medium",
        track="cp",
        patterns=["math", "number-theory"],
        related=["cp-math-gcd"],
        statement="""
            A grocer's balance scale has unlimited weights of `a` grams and `b` grams. A weight can go on either pan,
            so in effect you use `x` weights of `a` and `y` weights of `b` where a **negative** count means "on the
            other pan". To measure exactly `c` grams you need integers `x` and `y` with `a·x + b·y = c`.

            For each query, among all integer solutions pick the one with the **smallest `x` that is ≥ 0** and print
            `x` and `y`. If no solution exists at all, print `NONE`.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has `a`, `b` and `c`.",
        output_format="For each query, print `x y` or `NONE` on its own line.",
        constraints=["1 ≤ q ≤ 5000", "1 ≤ a, b ≤ 10^9", "-10^18 ≤ c ≤ 10^18"],
        hints=[
            "Every combination `a·x + b·y` is a multiple of `g = gcd(a, b)`. So when is there no solution?",
            "The extended Euclidean algorithm finds `x0, y0` with `a·x0 + b·y0 = g`. Scale it by `c / g`.",
            "All solutions have the form `x = x' + k·(b/g)`. So the smallest non-negative `x` is `x' mod (b/g)`, and then `y = (c − a·x) / b`. Reduce before multiplying to stay inside 64 bits.",
        ],
        approach="""
            Let `g = gcd(a, b)`. Any `a·x + b·y` is a multiple of `g`, so if `g` doesn't divide `c` there is **no
            solution**. Otherwise:

            1. The **extended Euclidean algorithm** returns `x0, y0` with `a·x0 + b·y0 = g` (it tracks the
               coefficients alongside the usual remainders). `|x0| ≤ b/g`.
            2. Multiplying by `c/g` gives one solution `x' = x0 · c/g`.
            3. If `(x, y)` solves it, so does `(x + b/g, y − a/g)`, and these steps reach **every** solution. So the
               possible `x` values are exactly one residue class modulo `B = b/g`, and the smallest non-negative one
               is `x = (x0 mod B) · ((c/g) mod B) mod B`.
            4. Then `y = (c − a·x) / b`, an exact division.

            Each query is **O(log min(a, b))**.

            Overflow is the main trap in C++ and Java: `x0 · (c/g)` can be about 10^27. Reducing both factors modulo
            `B ≤ 10^9` first keeps the product below 10^18. Also use a mod that is never negative (`c` may be
            negative), and note that `a·x < 10^18` so computing `y` is safe.
        """,
        complexity="O(log min(a, b)) per query",
        starter={
            "python": r"""
                import sys


                def smallest_solution(a: int, b: int, c: int) -> tuple[int, int] | None:
                    # Return (x, y) with a*x + b*y == c and the smallest x >= 0, or None if impossible.
                    return None


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q, out = int(data[0]), []
                    for i in range(q):
                        a, b, c = int(data[1 + 3 * i]), int(data[2 + 3 * i]), int(data[3 + 3 * i])
                        ans = smallest_solution(a, b, c)
                        out.append("NONE" if ans is None else f"{ans[0]} {ans[1]}")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;
                typedef long long ll;

                // Find x, y with a*x + b*y == c and the smallest x >= 0; return false if impossible.
                bool smallestSolution(ll a, ll b, ll c, ll& x, ll& y) {
                    return false;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    string out;
                    for (int i = 0; i < q; i++) {
                        ll a, b, c, x = 0, y = 0;
                        cin >> a >> b >> c;
                        if (smallestSolution(a, b, c, x, y)) out += to_string(x) + ' ' + to_string(y) + '\n';
                        else out += "NONE\n";
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {x, y} with a*x + b*y == c and the smallest x >= 0, or null if impossible.
                    static long[] smallestSolution(long a, long b, long c) {
                        return null;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            long a = nextLong(), b = nextLong(), c = nextLong();
                            long[] ans = smallestSolution(a, b, c);
                            sb.append(ans == null ? "NONE" : ans[0] + " " + ans[1]).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                def ext_gcd(a: int, b: int) -> tuple[int, int, int]:
                    # Returns (g, x, y) with a*x + b*y == g.
                    x0, y0, x1, y1 = 1, 0, 0, 1
                    while b:
                        k = a // b
                        a, b = b, a - k * b
                        x0, x1 = x1, x0 - k * x1
                        y0, y1 = y1, y0 - k * y1
                    return a, x0, y0


                def smallest_solution(a: int, b: int, c: int) -> tuple[int, int] | None:
                    g, x0, _ = ext_gcd(a, b)
                    if c % g:
                        return None
                    big_b = b // g
                    x = x0 * (c // g) % big_b
                    return (x, (c - a * x) // b)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q, out = int(data[0]), []
                    for i in range(q):
                        a, b, c = int(data[1 + 3 * i]), int(data[2 + 3 * i]), int(data[3 + 3 * i])
                        ans = smallest_solution(a, b, c)
                        out.append("NONE" if ans is None else f"{ans[0]} {ans[1]}")
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;
                typedef long long ll;

                // Returns g = gcd(a, b) and sets x, y with a*x + b*y == g.
                ll extGcd(ll a, ll b, ll& x, ll& y) {
                    ll x0 = 1, y0 = 0, x1 = 0, y1 = 1;
                    while (b) {
                        ll k = a / b, t;
                        t = a - k * b, a = b, b = t;
                        t = x0 - k * x1, x0 = x1, x1 = t;
                        t = y0 - k * y1, y0 = y1, y1 = t;
                    }
                    x = x0, y = y0;
                    return a;
                }

                ll modPos(ll v, ll m) { return ((v % m) + m) % m; }

                bool smallestSolution(ll a, ll b, ll c, ll& x, ll& y) {
                    ll x0, y0;
                    ll g = extGcd(a, b, x0, y0);
                    if (c % g != 0) return false;
                    ll B = b / g;
                    x = modPos(x0, B) * modPos(c / g, B) % B;  // both factors < 1e9
                    y = (c - a * x) / b;
                    return true;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    string out;
                    for (int i = 0; i < q; i++) {
                        ll a, b, c, x = 0, y = 0;
                        cin >> a >> b >> c;
                        if (smallestSolution(a, b, c, x, y)) out += to_string(x) + ' ' + to_string(y) + '\n';
                        else out += "NONE\n";
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Returns {g, x, y} with a*x + b*y == g.
                    static long[] extGcd(long a, long b) {
                        long x0 = 1, y0 = 0, x1 = 0, y1 = 1;
                        while (b != 0) {
                            long k = a / b, t;
                            t = a - k * b; a = b; b = t;
                            t = x0 - k * x1; x0 = x1; x1 = t;
                            t = y0 - k * y1; y0 = y1; y1 = t;
                        }
                        return new long[] {a, x0, y0};
                    }

                    static long[] smallestSolution(long a, long b, long c) {
                        long[] r = extGcd(a, b);
                        long g = r[0];
                        if (c % g != 0) return null;
                        long bigB = b / g;
                        long x = Math.floorMod(r[1], bigB) * Math.floorMod(c / g, bigB) % bigB;  // both factors < 1e9
                        return new long[] {x, (c - a * x) / b};
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            long a = nextLong(), b = nextLong(), c = nextLong();
                            long[] ans = smallestSolution(a, b, c);
                            sb.append(ans == null ? "NONE" : ans[0] + " " + ans[1]).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "3\n5 3 7\n4 6 9\n4 6 10",
            "3\n7 7 0\n2 5 -1\n1 1 1",
            "1\n1 1 0",
            "4\n1000000000 999999999 1\n1000000000 1000000000 1000000000000000000\n999999937 999999929 -1000000000000000000\n6 10 1000000000000000000",
            "4\n12 18 6\n12 18 3\n12 18 -6\n3 9 27",
            "3\n1 1000000000 999999999999999999\n1000000000 1 -999999999999999999\n2 4 7",
            "2\n17 5 0\n17 5 1",
            "3\n100 1 -1\n1 100 -1\n35 21 14",
        ],
        big=_dioph_big,
    ),
    # ------------------------------------------------------------------ matrix exponentiation
    problem(
        id="cricket-runs-ordered-ways-huge",
        title="Ways to score n runs in 1s, 2s and 3s",
        difficulty="medium",
        track="cp",
        patterns=["math", "matrix-exponentiation", "dp"],
        related=["cp-math-matrix"],
        statement="""
            A batting pair scores runs only as **singles, twos or threes** (no boundaries in this practice game). The
            order matters: `1 then 2` and `2 then 1` are different ways to reach 3 runs.

            For each of `q` targets `n`, print the number of ways to score **exactly** `n` runs, modulo
            `1 000 000 007`. Scoring 0 runs has exactly one way (do nothing). Targets can be as large as 10^18.
        """,
        input_format="The first line has `q`. The next `q` lines each have one target `n`.",
        output_format="Print each answer on its own line.",
        constraints=["1 ≤ q ≤ 500", "0 ≤ n ≤ 10^18"],
        hints=[
            "Look at the last scoring shot: `f(n) = f(n − 1) + f(n − 2) + f(n − 3)`. That's a simple DP, but 10^18 steps is far too many.",
            "Each step only moves the window `(f(k), f(k − 1), f(k − 2))` forward with the same linear rule. Write it as a 3×3 matrix times that vector.",
            "Raise the matrix to the power `n` by repeated squaring: O(log n) multiplications of 3×3 matrices. With `f(−1) = f(−2) = 0`, the answer is the top-left entry of `M^n`.",
        ],
        approach="""
            The last shot is a 1, 2 or 3, so `f(n) = f(n−1) + f(n−2) + f(n−3)` with `f(0) = 1` and
            `f(negative) = 0`. The loop is O(n), hopeless for `n = 10^18`.

            The step from `(f(k), f(k−1), f(k−2))` to `(f(k+1), f(k), f(k−1))` is a fixed **linear map**:

            ```
            [1 1 1]
            [1 0 0]
            [0 1 0]
            ```

            Starting from `(f(0), f(−1), f(−2)) = (1, 0, 0)`, after `n` steps we are at `M^n · (1, 0, 0)`, so
            `f(n)` is the **top-left entry of `M^n`**. Compute `M^n` with **binary exponentiation**: square the
            matrix for each bit of `n` and multiply it into the result when the bit is set. That's at most ~120
            products of 3×3 matrices, each 27 multiplications, so a query is **O(27 · log n)**.

            Keep every entry reduced mod `10^9 + 7`. In C++ and Java a single product of two residues is below
            `1.0·10^18`, and three of them summed stay under `2^63`, but reduce after each term to be safe.
            Trap: reading `n` into a 32-bit integer.
        """,
        complexity="O(log n) 3×3 matrix products per query",
        starter={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def ways(n: int) -> int:
                    # Return the number of ordered ways to score exactly n runs with 1s, 2s and 3s, mod MOD.
                    return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    print("\n".join(str(ways(int(v))) for v in data[1 : 1 + q]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                // Return the number of ordered ways to score exactly n runs with 1s, 2s and 3s, mod MOD.
                long long ways(long long n) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    for (int i = 0; i < q; i++) {
                        long long n;
                        cin >> n;
                        cout << ways(n) << '\n';
                    }
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    // Return the number of ordered ways to score exactly n runs with 1s, 2s and 3s, mod MOD.
                    static long ways(long n) {
                        return 0;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(ways(nextLong())).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def mat_mul(x: list[list[int]], y: list[list[int]]) -> list[list[int]]:
                    return [[sum(x[i][k] * y[k][j] for k in range(3)) % MOD for j in range(3)] for i in range(3)]


                def ways(n: int) -> int:
                    result = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
                    step = [[1, 1, 1], [1, 0, 0], [0, 1, 0]]
                    while n:
                        if n & 1:
                            result = mat_mul(result, step)
                        step = mat_mul(step, step)
                        n >>= 1
                    return result[0][0]


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    print("\n".join(str(ways(int(v))) for v in data[1 : 1 + q]))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;
                typedef array<array<long long, 3>, 3> Mat;

                Mat mul(const Mat& x, const Mat& y) {
                    Mat z{};
                    for (int i = 0; i < 3; i++)
                        for (int k = 0; k < 3; k++)
                            for (int j = 0; j < 3; j++) z[i][j] = (z[i][j] + x[i][k] * y[k][j]) % MOD;
                    return z;
                }

                long long ways(long long n) {
                    Mat result{}, step{};
                    for (int i = 0; i < 3; i++) result[i][i] = 1;
                    step[0] = {1, 1, 1};
                    step[1][0] = 1;
                    step[2][1] = 1;
                    for (; n; n >>= 1) {
                        if (n & 1) result = mul(result, step);
                        step = mul(step, step);
                    }
                    return result[0][0];
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    for (int i = 0; i < q; i++) {
                        long long n;
                        cin >> n;
                        cout << ways(n) << '\n';
                    }
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    static long[][] mul(long[][] x, long[][] y) {
                        long[][] z = new long[3][3];
                        for (int i = 0; i < 3; i++)
                            for (int k = 0; k < 3; k++)
                                for (int j = 0; j < 3; j++) z[i][j] = (z[i][j] + x[i][k] * y[k][j]) % MOD;
                        return z;
                    }

                    static long ways(long n) {
                        long[][] result = {{1, 0, 0}, {0, 1, 0}, {0, 0, 1}};
                        long[][] step = {{1, 1, 1}, {1, 0, 0}, {0, 1, 0}};
                        for (; n > 0; n >>= 1) {
                            if ((n & 1) == 1) result = mul(result, step);
                            step = mul(step, step);
                        }
                        return result[0][0];
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(ways(nextLong())).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "4\n3\n4\n5\n10",
            "3\n0\n1\n2",
            "1\n0",
            "3\n1000000000000000000\n999999999999999999\n123456789012345678",
            "4\n36\n37\n38\n39",
            "2\n100\n1000",
            "3\n6\n7\n8",
            "2\n4294967296\n2147483648",
        ],
        big=_runs_big,
    ),
    # ------------------------------------------------------------------ grid paths with nCr
    problem(
        id="rider-routes-around-roadworks",
        title="Delivery routes around a dug-up crossing",
        difficulty="medium",
        track="cp",
        patterns=["math", "combinatorics", "modular-arithmetic"],
        related=["cp-math-combinatorics", "cp-math-modular"],
        statement="""
            A delivery rider starts at crossing `(0, 0)` of a city grid and must reach the customer at `(a, b)`.
            Each move goes one block **east** (`x + 1`) or one block **north** (`y + 1`), so every route has exactly
            `a + b` moves.

            Crossing `(x, y)` is dug up for road works and can't be passed. How many routes avoid it? It is never the
            start or the customer's crossing, and it may lie outside the rectangle the rider can reach at all.
            Answer `q` such questions, each modulo `1 000 000 007`.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has `a`, `b`, `x` and `y`.",
        output_format="Print each answer on its own line.",
        constraints=["1 ≤ q ≤ 10^4", "0 ≤ a, b ≤ 5·10^5", "0 ≤ x, y ≤ 5·10^5 + 2", "(x, y) is neither (0, 0) nor (a, b)"],
        hints=[
            "Without the road works, a route is a choice of which `a` of the `a + b` moves go east: `C(a + b, a)`.",
            "Count the bad routes instead: those that pass through `(x, y)`. Such a route is a route to `(x, y)` followed by a route from there to `(a, b)`.",
            "Answer = `C(a+b, a) − C(x+y, x) · C((a−x)+(b−y), a−x)`, mod p. If `x > a` or `y > b`, no route can touch the crossing. Precompute factorials and inverse factorials up to 10^6.",
        ],
        approach="""
            A monotone route from `(0, 0)` to `(a, b)` is a word of `a` E's and `b` N's, so there are
            `C(a + b, a)` of them.

            Use **complementary counting**: subtract the routes that pass through the blocked crossing. A route
            visits `(x, y)` at most once (it only moves east or north), and each such route splits uniquely into a
            route `(0, 0) → (x, y)` and a route `(x, y) → (a, b)`. By the product rule there are
            `C(x + y, x) · C((a − x) + (b − y), a − x)` of them. If `x > a` or `y > b`, the crossing is unreachable
            and nothing is subtracted.

            With up to 10^4 queries and `a + b ≤ 10^6`, precompute `fact` and `inv_fact` up to 10^6 once (inverse
            of the last factorial by Fermat, then walk down), so each `C(n, k)` costs two multiplications.

            Total **O(N + q)**. Traps: a negative result after subtracting modulo `p` (add `p` back before printing),
            and calling `C` with negative arguments when the crossing lies outside the rectangle.
        """,
        complexity="O(N + q) with N = max(a + b)",
        starter={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def routes(queries: list[tuple[int, int, int, int]]) -> list[int]:
                    # For each (a, b, x, y), return the routes (0,0)->(a,b) avoiding (x, y), mod MOD.
                    return [0] * len(queries)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    vals = list(map(int, data[1 : 1 + 4 * q]))
                    queries = [tuple(vals[4 * i : 4 * i + 4]) for i in range(q)]
                    print("\n".join(map(str, routes(queries))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                // For each {a, b, x, y}, return the routes (0,0)->(a,b) avoiding (x, y), mod MOD.
                vector<long long> routes(const vector<array<int, 4>>& queries) {
                    return vector<long long>(queries.size(), 0);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<array<int, 4>> queries(q);
                    for (auto& t : queries) cin >> t[0] >> t[1] >> t[2] >> t[3];
                    string out;
                    for (long long v : routes(queries)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    // For each {a, b, x, y}, return the routes (0,0)->(a,b) avoiding (x, y), mod MOD.
                    static long[] routes(int[][] queries) {
                        return new long[queries.length];
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[][] queries = new int[q][4];
                        for (int i = 0; i < q; i++)
                            for (int j = 0; j < 4; j++) queries[i][j] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (long v : routes(queries)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def routes(queries: list[tuple[int, int, int, int]]) -> list[int]:
                    m = max(a + b for a, b, _, _ in queries)
                    fact = [1] * (m + 1)
                    for i in range(1, m + 1):
                        fact[i] = fact[i - 1] * i % MOD
                    inv = [1] * (m + 1)
                    inv[m] = pow(fact[m], MOD - 2, MOD)
                    for i in range(m, 0, -1):
                        inv[i - 1] = inv[i] * i % MOD

                    def choose(n: int, k: int) -> int:
                        return fact[n] * inv[k] % MOD * inv[n - k] % MOD

                    res = []
                    for a, b, x, y in queries:
                        total = choose(a + b, a)
                        if x <= a and y <= b:
                            total -= choose(x + y, x) * choose(a - x + b - y, a - x)
                        res.append(total % MOD)
                    return res


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q = int(data[0])
                    vals = list(map(int, data[1 : 1 + 4 * q]))
                    queries = [tuple(vals[4 * i : 4 * i + 4]) for i in range(q)]
                    print("\n".join(map(str, routes(queries))))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                long long power(long long b, long long e) {
                    long long r = 1;
                    for (b %= MOD; e; e >>= 1, b = b * b % MOD)
                        if (e & 1) r = r * b % MOD;
                    return r;
                }

                vector<long long> routes(const vector<array<int, 4>>& queries) {
                    int m = 0;
                    for (auto& t : queries) m = max(m, t[0] + t[1]);
                    vector<long long> fact(m + 1, 1), inv(m + 1, 1);
                    for (int i = 1; i <= m; i++) fact[i] = fact[i - 1] * i % MOD;
                    inv[m] = power(fact[m], MOD - 2);
                    for (int i = m; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
                    auto choose = [&](int n, int k) { return fact[n] * inv[k] % MOD * inv[n - k] % MOD; };
                    vector<long long> res;
                    res.reserve(queries.size());
                    for (auto& [a, b, x, y] : queries) {
                        long long total = choose(a + b, a);
                        if (x <= a && y <= b) total = (total - choose(x + y, x) * choose(a - x + b - y, a - x) % MOD + MOD) % MOD;
                        res.push_back(total);
                    }
                    return res;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    vector<array<int, 4>> queries(q);
                    for (auto& t : queries) cin >> t[0] >> t[1] >> t[2] >> t[3];
                    string out;
                    for (long long v : routes(queries)) out += to_string(v) + '\n';
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;
                    static long[] fact, inv;

                    static long power(long b, long e) {
                        long r = 1;
                        for (b %= MOD; e > 0; e >>= 1, b = b * b % MOD)
                            if ((e & 1) == 1) r = r * b % MOD;
                        return r;
                    }

                    static long choose(int n, int k) {
                        return fact[n] * inv[k] % MOD * inv[n - k] % MOD;
                    }

                    static long[] routes(int[][] queries) {
                        int m = 0;
                        for (int[] t : queries) m = Math.max(m, t[0] + t[1]);
                        fact = new long[m + 1];
                        inv = new long[m + 1];
                        fact[0] = 1;
                        for (int i = 1; i <= m; i++) fact[i] = fact[i - 1] * i % MOD;
                        inv[m] = power(fact[m], MOD - 2);
                        for (int i = m; i > 0; i--) inv[i - 1] = inv[i] * i % MOD;
                        long[] res = new long[queries.length];
                        for (int i = 0; i < queries.length; i++) {
                            int a = queries[i][0], b = queries[i][1], x = queries[i][2], y = queries[i][3];
                            long total = choose(a + b, a);
                            if (x <= a && y <= b) total = (total - choose(x + y, x) * choose(a - x + b - y, a - x) % MOD + MOD) % MOD;
                            res[i] = total;
                        }
                        return res;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        int[][] queries = new int[q][4];
                        for (int i = 0; i < q; i++)
                            for (int j = 0; j < 4; j++) queries[i][j] = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (long v : routes(queries)) sb.append(v).append('\n');
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "3\n2 2 1 1\n3 2 1 0\n2 2 3 0",
            "3\n1 1 1 0\n1 1 0 1\n0 5 0 2",
            "1\n0 1 1 1",
            "3\n500000 500000 250000 250000\n500000 500000 1 0\n500000 500000 500000 499999",
            "4\n4 0 2 0\n4 0 0 1\n0 0 1 0\n0 0 5 5",
            "3\n10 10 5 5\n10 10 0 10\n10 10 10 0",
            "2\n3 3 2 1\n3 3 4 3",
            "3\n30 40 15 39\n7 9 7 8\n1 500000 0 250000",
        ],
        big=_grid_big,
    ),
    # ------------------------------------------------------------------ CRT for two congruences
    problem(
        id="two-train-timetables-merge",
        title="When do two timetables line up?",
        difficulty="hard",
        track="cp",
        patterns=["math", "number-theory", "crt"],
        related=["cp-math-advanced-nt", "cp-math-gcd"],
        statement="""
            A local train passes a level crossing at minutes `a1, a1 + m1, a1 + 2·m1, ...` (it has been doing so
            forever, so think of every minute `x` with `x mod m1 = a1`). A goods train passes at every minute `x` with
            `x mod m2 = a2`.

            For each query, print the **smallest minute `x ≥ 0`** when both trains are due, or `-1` if that never
            happens. The periods need not be coprime.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has `a1`, `m1`, `a2` and `m2`.",
        output_format="Print each answer on its own line.",
        constraints=[
            "1 ≤ q ≤ 5000",
            "1 ≤ m1, m2 ≤ 10^12",
            "0 ≤ a1 < m1, 0 ≤ a2 < m2",
            "lcm(m1, m2) ≤ 10^18",
        ],
        hints=[
            "Every valid `x` looks like `a1 + m1·t`. Plug that into the second rule: `m1·t ≡ a2 − a1 (mod m2)`.",
            "With `g = gcd(m1, m2)`, that has a solution only if `g` divides `a2 − a1`. Divide everything by `g` and invert `m1/g` modulo `m2/g` with the extended Euclidean algorithm.",
            "Take `t` in `[0, m2/g)`; then `x = a1 + m1·t` is already the smallest answer (it is below `lcm`). In C++/Java the product inside the modulus can reach 10^24: use `__int128` or `BigInteger`/`Math.multiplyHigh` for that one step.",
        ],
        approach="""
            Write every candidate as `x = a1 + m1·t`. It also satisfies the second rule exactly when
            `m1·t ≡ a2 − a1 (mod m2)`.

            Let `g = gcd(m1, m2)`. The left side is a multiple of `g` modulo `m2`, so if `g ∤ (a2 − a1)` there is
            **no answer** (`-1`). Otherwise divide by `g`: `(m1/g)·t ≡ (a2 − a1)/g (mod m2/g)`. Now `m1/g` and
            `m2/g` are coprime, so the **extended Euclidean algorithm** gives the inverse `p` of `m1/g` modulo
            `m2/g` (from `p·m1 + r·m2 = g`), and `t ≡ p·(a2 − a1)/g (mod m2/g)`.

            Choosing `t` in `[0, m2/g)` makes `x = a1 + m1·t < m1·(m2/g) = lcm(m1, m2)`. All solutions differ by
            multiples of the lcm (this is the **Chinese remainder theorem** for non-coprime moduli), so this `x` is
            the smallest non-negative one.

            Each query is **O(log m)**. The hard part is overflow: `p` and `(a2 − a1)/g` are each up to 10^12, so
            their product needs 128-bit arithmetic (or `BigInteger` in Java) before reducing modulo `m2/g`. After
            that, `m1·t < lcm ≤ 10^18` fits in 64 bits. Also make `a2 − a1` non-negative modulo `m2/g` first.
        """,
        complexity="O(log m) per query",
        starter={
            "python": r"""
                import sys


                def first_meeting(a1: int, m1: int, a2: int, m2: int) -> int:
                    # Return the smallest x >= 0 with x % m1 == a1 and x % m2 == a2, or -1.
                    return -1


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q, out = int(data[0]), []
                    for i in range(q):
                        a1, m1, a2, m2 = (int(v) for v in data[1 + 4 * i : 5 + 4 * i])
                        out.append(str(first_meeting(a1, m1, a2, m2)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;
                typedef long long ll;

                // Return the smallest x >= 0 with x % m1 == a1 and x % m2 == a2, or -1.
                ll firstMeeting(ll a1, ll m1, ll a2, ll m2) {
                    return -1;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    string out;
                    for (int i = 0; i < q; i++) {
                        ll a1, m1, a2, m2;
                        cin >> a1 >> m1 >> a2 >> m2;
                        out += to_string(firstMeeting(a1, m1, a2, m2)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.math.BigInteger;
                import java.util.*;

                public class Main {
                    // Return the smallest x >= 0 with x % m1 == a1 and x % m2 == a2, or -1.
                    static long firstMeeting(long a1, long m1, long a2, long m2) {
                        return -1;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            long a1 = nextLong(), m1 = nextLong(), a2 = nextLong(), m2 = nextLong();
                            sb.append(firstMeeting(a1, m1, a2, m2)).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys


                def ext_gcd(a: int, b: int) -> tuple[int, int, int]:
                    x0, y0, x1, y1 = 1, 0, 0, 1
                    while b:
                        k = a // b
                        a, b = b, a - k * b
                        x0, x1 = x1, x0 - k * x1
                        y0, y1 = y1, y0 - k * y1
                    return a, x0, y0


                def first_meeting(a1: int, m1: int, a2: int, m2: int) -> int:
                    g, p, _ = ext_gcd(m1, m2)  # p*m1 + r*m2 == g
                    if (a2 - a1) % g:
                        return -1
                    step = m2 // g
                    t = (a2 - a1) // g % step * (p % step) % step
                    return a1 + m1 * t


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    q, out = int(data[0]), []
                    for i in range(q):
                        a1, m1, a2, m2 = (int(v) for v in data[1 + 4 * i : 5 + 4 * i])
                        out.append(str(first_meeting(a1, m1, a2, m2)))
                    print("\n".join(out))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;
                typedef long long ll;

                ll extGcd(ll a, ll b, ll& x, ll& y) {
                    ll x0 = 1, y0 = 0, x1 = 0, y1 = 1;
                    while (b) {
                        ll k = a / b, t;
                        t = a - k * b, a = b, b = t;
                        t = x0 - k * x1, x0 = x1, x1 = t;
                        t = y0 - k * y1, y0 = y1, y1 = t;
                    }
                    x = x0, y = y0;
                    return a;
                }

                ll firstMeeting(ll a1, ll m1, ll a2, ll m2) {
                    ll p, r;
                    ll g = extGcd(m1, m2, p, r);  // p*m1 + r*m2 == g
                    if ((a2 - a1) % g != 0) return -1;
                    ll step = m2 / g;
                    ll diff = (((a2 - a1) / g) % step + step) % step;
                    ll inv = (p % step + step) % step;
                    ll t = (ll)((__int128)diff * inv % step);
                    return a1 + m1 * t;  // below lcm(m1, m2) <= 1e18
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    string out;
                    for (int i = 0; i < q; i++) {
                        ll a1, m1, a2, m2;
                        cin >> a1 >> m1 >> a2 >> m2;
                        out += to_string(firstMeeting(a1, m1, a2, m2)) + '\n';
                    }
                    cout << out;
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.math.BigInteger;
                import java.util.*;

                public class Main {
                    // Returns {g, x, y} with a*x + b*y == g.
                    static long[] extGcd(long a, long b) {
                        long x0 = 1, y0 = 0, x1 = 0, y1 = 1;
                        while (b != 0) {
                            long k = a / b, t;
                            t = a - k * b; a = b; b = t;
                            t = x0 - k * x1; x0 = x1; x1 = t;
                            t = y0 - k * y1; y0 = y1; y1 = t;
                        }
                        return new long[] {a, x0, y0};
                    }

                    static long firstMeeting(long a1, long m1, long a2, long m2) {
                        long[] e = extGcd(m1, m2);  // e[1]*m1 + e[2]*m2 == g
                        long g = e[0];
                        if ((a2 - a1) % g != 0) return -1;
                        long step = m2 / g;
                        long diff = Math.floorMod((a2 - a1) / g, step);
                        long inv = Math.floorMod(e[1], step);
                        long t = BigInteger.valueOf(diff).multiply(BigInteger.valueOf(inv)).mod(BigInteger.valueOf(step)).longValue();
                        return a1 + m1 * t;  // below lcm(m1, m2) <= 1e18
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        int q = nextInt();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) {
                            long a1 = nextLong(), m1 = nextLong(), a2 = nextLong(), m2 = nextLong();
                            sb.append(firstMeeting(a1, m1, a2, m2)).append('\n');
                        }
                        System.out.print(sb);
                    }
                }
            """),
        },
        tests=[
            "3\n2 5 3 7\n1 4 3 6\n2 4 1 6",
            "3\n0 1 0 1\n0 10 0 15\n9 10 14 15",
            "1\n0 1 0 1",
            "3\n999999999999 1000000000000 999999 1000000\n3 1000000000000 999999 1000000\n123456 1000000 654321 999999",
            "4\n5 6 5 6\n5 6 4 6\n0 7 6 7\n4 8 0 4",
            "3\n12345678 999999000001 1 999999\n0 1000000000 999999999 1000000000\n0 1 3 5",
            "2\n999999999999 1000000000000 999998 999999\n1 2 0 2",
            "3\n100 1000 1100 2000\n100 1000 600 2000\n17 30 2 45",
        ],
        big=_crt_big,
    ),
    # ------------------------------------------------------------------ divisor blocks / hyperbola
    problem(
        id="sum-of-all-divisors-to-trillion",
        title="Add up every divisor of every number up to n",
        difficulty="hard",
        track="cp",
        patterns=["math", "number-theory", "divisor-blocks"],
        related=["cp-math-floor"],
        statement="""
            Write down every number from `1` to `n`, list all the divisors of each, and add **all** of those
            divisors together. For `n = 4` that is `1 + (1+2) + (1+3) + (1+2+4) = 15`.

            Print the total modulo `1 000 000 007`. `n` can be as large as 10^12, so even a loop up to `n` is too
            slow.
        """,
        input_format="One line with `n`.",
        output_format="Print the total modulo `1 000 000 007`.",
        constraints=["1 ≤ n ≤ 10^12"],
        hints=[
            "Swap the order: instead of asking \"what divides k?\", ask \"how many k ≤ n does d divide?\". Each `d` is added `⌊n/d⌋` times, so the total is `Σ d·⌊n/d⌋`.",
            "`⌊n/d⌋` takes only about `2√n` different values, and for a block of consecutive `d` with the same value `v`, the `d`s form an arithmetic series. The block starting at `d` ends at `n / (n / d)`.",
            "Or count pairs `(d, m)` with `d·m ≤ n` (the sum of `d`) by the hyperbola trick: `Σ_{d≤s} d·⌊n/d⌋ + Σ_{m≤s} T(⌊n/m⌋) − s·T(s)` with `s = ⌊√n⌋` and `T(x) = x(x+1)/2`. Reduce mod p carefully.",
        ],
        approach="""
            Each `d` divides exactly `⌊n/d⌋` numbers in `1..n`, so the answer is `S = Σ_{d=1}^{n} d · ⌊n/d⌋`, still
            10^12 terms.

            **Divisor blocks.** `⌊n/d⌋` changes value only about `2√n` times. For a block `d ∈ [l, r]` with
            `r = ⌊n / ⌊n/l⌋⌋`, every term has the same `v = ⌊n/l⌋`, so the block adds
            `v · (l + ... + r) = v · (T(r) − T(l − 1))` with `T(x) = x(x+1)/2`. That's **O(√n)** blocks.

            **Dirichlet hyperbola** (one loop to `√n`, nice in Python). `S` counts pairs `(d, m)` with `d·m ≤ n`,
            adding `d`. With `s = ⌊√n⌋`, every pair has `d ≤ s` or `m ≤ s` (or both):

            `S = Σ_{d≤s} d·⌊n/d⌋ + Σ_{m≤s} T(⌊n/m⌋) − s·T(s)`

            where the last term removes pairs with both `d ≤ s` and `m ≤ s`, counted twice.

            Either way it's **O(√n) ≈ 10^6** steps. Overflow is the trap: `T(10^12)` is about `5·10^23`. In C++ and
            Java, halve the even factor of `x(x+1)` first, then reduce both factors mod p before multiplying, and
            add `p` before taking a final mod after the subtraction.
        """,
        complexity="O(√n)",
        starter={
            "python": r"""
                import sys

                MOD = 1_000_000_007


                def divisor_total(n: int) -> int:
                    # Return the sum of all divisors of all numbers 1..n, mod MOD.
                    return 0


                def main() -> None:
                    n = int(sys.stdin.read().split()[0])
                    print(divisor_total(n))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                // Return the sum of all divisors of all numbers 1..n, mod MOD.
                long long divisorTotal(long long n) {
                    return 0;
                }

                int main() {
                    long long n;
                    cin >> n;
                    cout << divisorTotal(n) << '\n';
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    // Return the sum of all divisors of all numbers 1..n, mod MOD.
                    static long divisorTotal(long n) {
                        return 0;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        System.out.println(divisorTotal(nextLong()));
                    }
                }
            """),
        },
        solution={
            "python": r"""
                import sys
                from math import isqrt

                MOD = 1_000_000_007


                def divisor_total(n: int) -> int:
                    s = isqrt(n)
                    total = 0
                    for d in range(1, s + 1):
                        v = n // d
                        total += d * v + v * (v + 1) // 2
                    total -= s * (s * (s + 1) // 2)
                    return total % MOD


                def main() -> None:
                    n = int(sys.stdin.read().split()[0])
                    print(divisor_total(n))


                main()
            """,
            "cpp": r"""
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1'000'000'007;

                // x(x+1)/2 mod MOD, without overflow
                long long tri(long long x) {
                    long long a = x, b = x + 1;
                    if (a % 2 == 0) a /= 2;
                    else b /= 2;
                    return (a % MOD) * (b % MOD) % MOD;
                }

                long long divisorTotal(long long n) {
                    long long total = 0;
                    for (long long l = 1; l <= n;) {
                        long long v = n / l, r = n / v;  // every d in [l, r] has n / d == v
                        long long block = (tri(r) - tri(l - 1) + MOD) % MOD;
                        total = (total + (v % MOD) * block) % MOD;
                        l = r + 1;
                    }
                    return total;
                }

                int main() {
                    long long n;
                    cin >> n;
                    cout << divisorTotal(n) << '\n';
                }
            """,
            "java": _java(r"""
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    // x(x+1)/2 mod MOD, without overflow
                    static long tri(long x) {
                        long a = x, b = x + 1;
                        if (a % 2 == 0) a /= 2;
                        else b /= 2;
                        return (a % MOD) * (b % MOD) % MOD;
                    }

                    static long divisorTotal(long n) {
                        long total = 0;
                        for (long l = 1; l <= n; ) {
                            long v = n / l, r = n / v;  // every d in [l, r] has n / d == v
                            long block = (tri(r) - tri(l - 1) + MOD) % MOD;
                            total = (total + (v % MOD) * block) % MOD;
                            l = r + 1;
                        }
                        return total;
                    }

                    //READER

                    public static void main(String[] args) throws IOException {
                        System.out.println(divisorTotal(nextLong()));
                    }
                }
            """),
        },
        tests=[
            "4",
            "10",
            "1",
            "2",
            "1000000000000",
            "999999999999",
            "36",
            "1000000",
            "999966000289",
            "123456789012",
        ],
        big=lambda: ["999999999989"],
    ),
]

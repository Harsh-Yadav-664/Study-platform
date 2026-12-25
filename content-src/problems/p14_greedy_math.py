"""Greedy choices and maths for coding rounds. All statements, stories and tests are original."""
from __future__ import annotations

import random
import re

from plib import code, md, problem

# ---------------------------------------------------------------------------------------------
# Small helpers so each problem's starter and solution share one program skeleton per language.
# A template line `<<NAME>>` is replaced by a block of code at that line's indentation.
# ---------------------------------------------------------------------------------------------

_JIO = r"""
    static StreamTokenizer in;

    static void openInput() {
        in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in)));
        in.resetSyntax();
        in.wordChars(33, 255);
        in.whitespaceChars(0, 32);
    }

    static String next() throws IOException {
        in.nextToken();
        return in.sval;
    }

    static int nextInt() throws IOException {
        return Integer.parseInt(next());
    }

    static long nextLong() throws IOException {
        return Long.parseLong(next());
    }
"""


def _fill(tmpl: str, parts: dict[str, str], lang: str) -> str:
    out: list[str] = []
    for line in md(tmpl).split("\n"):
        s = line.strip()
        if s.startswith("<<") and s.endswith(">>") and s[2:-2] in parts:
            ind = line[: len(line) - len(line.lstrip())]
            block = parts[s[2:-2]]
            if block.strip():
                out.extend(ind + l if l.strip() else "" for l in md(block).split("\n"))
        else:
            out.append(line)
    text = "\n".join(out)
    return re.sub(r"\n{4,}", "\n\n\n", text) if lang == "python" else re.sub(r"\n{3,}", "\n\n", text)


def _progs(tmpl: dict[str, str], default: dict[str, str], body: dict[str, str], helpers: dict[str, str] | None = None):
    """Returns (starter, solution) dicts for python/cpp/java."""
    helpers = helpers or {}
    starter, solution = {}, {}
    for lang in ("python", "cpp", "java"):
        common = {"JIO": _JIO}
        starter[lang] = _fill(tmpl[lang], {**common, "HELPERS": "", "BODY": default[lang]}, lang)
        solution[lang] = _fill(tmpl[lang], {**common, "HELPERS": helpers.get(lang, ""), "BODY": body[lang]}, lang)
    return starter, solution


def _array_templates(comment: str, py_sig: str, cpp_sig: str, java_sig: str, py_print: str, cpp_print: str, java_print: str):
    """Programs that read `n` then `n` integers and call solve(a)."""
    return {
        "python": f"""
            import sys

            <<HELPERS>>

            # {comment}
            def solve(a: list[int]) -> {py_sig}:
                <<BODY>>


            def main() -> None:
                data = sys.stdin.read().split()
                n = int(data[0])
                a = [int(x) for x in data[1 : 1 + n]]
                {py_print}


            main()
        """,
        "cpp": f"""
            #include <bits/stdc++.h>
            using namespace std;

            <<HELPERS>>

            // {comment}
            {cpp_sig} solve(const vector<long long>& a) {{
                <<BODY>>
            }}

            int main() {{
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                int n;
                cin >> n;
                vector<long long> a(n);
                for (auto& x : a) cin >> x;
                {cpp_print}
            }}
        """,
        "java": f"""
            import java.io.*;
            import java.util.*;

            public class Main {{
                <<JIO>>

                <<HELPERS>>

                // {comment}
                static {java_sig} solve(long[] a) {{
                    <<BODY>>
                }}

                public static void main(String[] args) throws IOException {{
                    openInput();
                    int n = nextInt();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    {java_print}
                }}
            }}
        """,
    }


# ---------------------------------------------------------------------------------------------
# 1. Can we reach the last stone?
# ---------------------------------------------------------------------------------------------

_REACH_S, _REACH_X = _progs(
    _array_templates(
        "Return True if the last stone can be reached from stone 0.",
        "bool", "bool", "boolean",
        'print("YES" if solve(a) else "NO")',
        'cout << (solve(a) ? "YES" : "NO") << \'\\n\';',
        'System.out.println(solve(a) ? "YES" : "NO");',
    ),
    default={"python": "return False", "cpp": "return false;", "java": "return false;"},
    body={
        "python": """
            far = 0  # furthest stone reachable so far
            for i, step in enumerate(a):
                if i > far:
                    return False  # stone i can't be reached, so nothing after it can
                far = max(far, i + step)
            return True
        """,
        "cpp": """
            long long far = 0;  // furthest stone reachable so far
            for (long long i = 0; i < (long long)a.size(); i++) {
                if (i > far) return false;  // stone i can't be reached
                far = max(far, i + a[i]);
            }
            return true;
        """,
        "java": """
            long far = 0;  // furthest stone reachable so far
            for (int i = 0; i < a.length; i++) {
                if (i > far) return false;  // stone i can't be reached
                far = Math.max(far, i + a[i]);
            }
            return true;
        """,
    },
)


def _stones_big():
    rnd = random.Random(1401)
    n = 100_000
    a = [rnd.randint(1, 5) for _ in range(n)]
    b = a[:]
    # A wall of zeros that the jumps before it can't clear.
    for i in range(60_000, 60_010):
        b[i] = 0
    for i in range(59_990, 60_000):
        b[i] = min(b[i], 60_000 - i)
    return [f"{n}\n{' '.join(map(str, a))}", f"{n}\n{' '.join(map(str, b))}"]


# ---------------------------------------------------------------------------------------------
# 2. Fewest hops
# ---------------------------------------------------------------------------------------------

_HOPS_S, _HOPS_X = _progs(
    _array_templates(
        "Return the fewest jumps from stone 0 to the last stone, or -1 if it can't be reached.",
        "int", "int", "int",
        "print(solve(a))",
        "cout << solve(a) << '\\n';",
        "System.out.println(solve(a));",
    ),
    default={"python": "return -1", "cpp": "return -1;", "java": "return -1;"},
    body={
        "python": """
            n = len(a)
            jumps, end, far = 0, 0, 0  # stones 0..end are reachable with `jumps` jumps
            for i in range(n - 1):
                far = max(far, i + a[i])
                if i == end:  # we've used up this jump's range: take one more
                    if far <= i:
                        return -1
                    jumps += 1
                    end = far
                    if end >= n - 1:
                        break
            return jumps
        """,
        "cpp": """
            int n = a.size();
            long long end = 0, far = 0;  // stones 0..end are reachable with `jumps` jumps
            int jumps = 0;
            for (int i = 0; i < n - 1; i++) {
                far = max(far, i + a[i]);
                if (i == end) {  // this jump's range is used up: take one more
                    if (far <= i) return -1;
                    jumps++;
                    end = far;
                    if (end >= n - 1) break;
                }
            }
            return jumps;
        """,
        "java": """
            int n = a.length;
            long end = 0, far = 0;  // stones 0..end are reachable with `jumps` jumps
            int jumps = 0;
            for (int i = 0; i < n - 1; i++) {
                far = Math.max(far, i + a[i]);
                if (i == end) {  // this jump's range is used up: take one more
                    if (far <= i) return -1;
                    jumps++;
                    end = far;
                    if (end >= n - 1) break;
                }
            }
            return jumps;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 3. Circular route: where to start
# ---------------------------------------------------------------------------------------------

_RING_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the smallest pump index to start from and finish the whole loop, or -1 if none works.
        def solve(fuel: list[int], need: list[int]) -> int:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            fuel = [int(x) for x in data[1 : 1 + n]]
            need = [int(x) for x in data[1 + n : 1 + 2 * n]]
            print(solve(fuel, need))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the smallest pump index to start from and finish the whole loop, or -1 if none works.
        int solve(const vector<long long>& fuel, const vector<long long>& need) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<long long> fuel(n), need(n);
            for (auto& x : fuel) cin >> x;
            for (auto& x : need) cin >> x;
            cout << solve(fuel, need) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the smallest pump index to start from and finish the whole loop, or -1 if none works.
            static int solve(long[] fuel, long[] need) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                long[] fuel = new long[n], need = new long[n];
                for (int i = 0; i < n; i++) fuel[i] = nextLong();
                for (int i = 0; i < n; i++) need[i] = nextLong();
                System.out.println(solve(fuel, need));
            }
        }
    """,
}

_RING_S, _RING_X = _progs(
    _RING_T,
    default={"python": "return -1", "cpp": "return -1;", "java": "return -1;"},
    body={
        "python": """
            total = 0  # fuel left over after the whole loop, from any start
            tank = 0  # fuel in the tank since the current candidate start
            start = 0
            for i in range(len(fuel)):
                gain = fuel[i] - need[i]
                total += gain
                tank += gain
                if tank < 0:
                    # Can't get past pump i from `start`, nor from any pump between: try the next one.
                    start = i + 1
                    tank = 0
            return start if total >= 0 else -1
        """,
        "cpp": """
            long long total = 0, tank = 0;
            int start = 0;
            for (int i = 0; i < (int)fuel.size(); i++) {
                long long gain = fuel[i] - need[i];
                total += gain;
                tank += gain;
                if (tank < 0) {  // stuck after pump i: no pump in start..i can be the start
                    start = i + 1;
                    tank = 0;
                }
            }
            return total >= 0 ? start : -1;
        """,
        "java": """
            long total = 0, tank = 0;
            int start = 0;
            for (int i = 0; i < fuel.length; i++) {
                long gain = fuel[i] - need[i];
                total += gain;
                tank += gain;
                if (tank < 0) {  // stuck after pump i: no pump in start..i can be the start
                    start = i + 1;
                    tank = 0;
                }
            }
            return total >= 0 ? start : -1;
        """,
    },
)


def _ring_big():
    rnd = random.Random(1403)
    n = 30_000
    out = []
    for shift in (0, 1):
        fuel = [rnd.randint(0, 1000) for _ in range(n)]
        need = [rnd.randint(0, 1000) for _ in range(n)]
        # Balance the totals exactly (first case) or leave the fuel one litre short (second case),
        # spreading the top-up over many pumps so every value stays within the limits.
        diff = sum(fuel) - sum(need) + shift
        arr = need if diff > 0 else fuel
        left = abs(diff)
        for j in rnd.sample(range(n), n):
            if left == 0:
                break
            add = min(left, 10**4 - arr[j])
            arr[j] += add
            left -= add
        out.append(f"{n}\n{' '.join(map(str, fuel))}\n{' '.join(map(str, need))}")
    return out


# ---------------------------------------------------------------------------------------------
# 4. Partition labels
# ---------------------------------------------------------------------------------------------

_ZONES_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the sizes of the pieces, left to right, when s is cut into as many pieces as possible
        # so that every letter appears in only one piece.
        def solve(s: str) -> list[int]:
            <<BODY>>


        def main() -> None:
            s = sys.stdin.read().split()[0]
            sizes = solve(s)
            print(len(sizes))
            print(" ".join(map(str, sizes)))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the sizes of the pieces, left to right, when s is cut into as many pieces as possible
        // so that every letter appears in only one piece.
        vector<int> solve(const string& s) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string s;
            cin >> s;
            auto sizes = solve(s);
            cout << sizes.size() << '\\n';
            for (int i = 0; i < (int)sizes.size(); i++) cout << (i ? " " : "") << sizes[i];
            cout << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the sizes of the pieces, left to right, when s is cut into as many pieces as possible
            // so that every letter appears in only one piece.
            static List<Integer> solve(String s) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                String s = next();
                List<Integer> sizes = solve(s);
                StringBuilder sb = new StringBuilder();
                sb.append(sizes.size()).append('\\n');
                for (int i = 0; i < sizes.size(); i++) sb.append(i > 0 ? " " : "").append(sizes.get(i));
                System.out.println(sb);
            }
        }
    """,
}

_ZONES_S, _ZONES_X = _progs(
    _ZONES_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    body={
        "python": """
            last = {ch: i for i, ch in enumerate(s)}  # last position of every letter
            sizes: list[int] = []
            start = end = 0
            for i, ch in enumerate(s):
                end = max(end, last[ch])  # this piece must reach at least here
                if i == end:  # every letter seen so far ends inside the piece: cut
                    sizes.append(end - start + 1)
                    start = i + 1
            return sizes
        """,
        "cpp": """
            int last[26];
            for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;
            vector<int> sizes;
            int start = 0, end = 0;
            for (int i = 0; i < (int)s.size(); i++) {
                end = max(end, last[s[i] - 'a']);  // this piece must reach at least here
                if (i == end) {  // every letter seen so far ends inside the piece: cut
                    sizes.push_back(end - start + 1);
                    start = i + 1;
                }
            }
            return sizes;
        """,
        "java": """
            int[] last = new int[26];
            for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;
            List<Integer> sizes = new ArrayList<>();
            int start = 0, end = 0;
            for (int i = 0; i < s.length(); i++) {
                end = Math.max(end, last[s.charAt(i) - 'a']);  // this piece must reach at least here
                if (i == end) {  // every letter seen so far ends inside the piece: cut
                    sizes.add(end - start + 1);
                    start = i + 1;
                }
            }
            return sizes;
        """,
    },
)


def _zones_big():
    rnd = random.Random(1404)
    # Blocks of private letters with occasional long-range repeats that merge blocks.
    parts = []
    for _ in range(4000):
        alphabet = rnd.sample("abcdefghijklmnopqrstuvwxyz", 3)
        parts.append("".join(rnd.choice(alphabet) for _ in range(rnd.randint(5, 40))))
    s1 = "".join(parts)[:200_000]
    s2 = "".join(rnd.choice("abcdefghijklmnopqrstuvwxy") for _ in range(199_999)) + "z"
    return [s1, s2]


# ---------------------------------------------------------------------------------------------
# 5. Snacks to children
# ---------------------------------------------------------------------------------------------

_SNACK_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the largest number of children who can each get one packet at least as big as their appetite.
        def solve(appetite: list[int], packets: list[int]) -> int:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n, m = int(data[0]), int(data[1])
            appetite = [int(x) for x in data[2 : 2 + n]]
            packets = [int(x) for x in data[2 + n : 2 + n + m]]
            print(solve(appetite, packets))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the largest number of children who can each get one packet at least as big as their appetite.
        int solve(vector<int> appetite, vector<int> packets) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m;
            cin >> n >> m;
            vector<int> appetite(n), packets(m);
            for (auto& x : appetite) cin >> x;
            for (auto& x : packets) cin >> x;
            cout << solve(appetite, packets) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the largest number of children who can each get one packet at least as big as their appetite.
            static int solve(int[] appetite, int[] packets) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                int m = nextInt();
                int[] appetite = new int[n], packets = new int[m];
                for (int i = 0; i < n; i++) appetite[i] = nextInt();
                for (int i = 0; i < m; i++) packets[i] = nextInt();
                System.out.println(solve(appetite, packets));
            }
        }
    """,
}

_SNACK_S, _SNACK_X = _progs(
    _SNACK_T,
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    body={
        "python": """
            appetite = sorted(appetite)
            packets = sorted(packets)
            fed = 0  # children fed so far = index of the least hungry child still waiting
            for size in packets:  # smallest packets first
                if fed < len(appetite) and size >= appetite[fed]:
                    fed += 1
            return fed
        """,
        "cpp": """
            sort(appetite.begin(), appetite.end());
            sort(packets.begin(), packets.end());
            int fed = 0;  // children fed so far = index of the least hungry child still waiting
            for (int size : packets)
                if (fed < (int)appetite.size() && size >= appetite[fed]) fed++;
            return fed;
        """,
        "java": """
            int[] g = appetite.clone(), p = packets.clone();
            Arrays.sort(g);
            Arrays.sort(p);
            int fed = 0;  // children fed so far = index of the least hungry child still waiting
            for (int size : p)
                if (fed < g.length && size >= g[fed]) fed++;
            return fed;
        """,
    },
)


def _snack_big():
    rnd = random.Random(1405)
    n, m = 20_000, 20_000
    g = [rnd.randint(1, 10**5) for _ in range(n)]
    p = [rnd.randint(1, 10**5) for _ in range(m)]
    return [f"{n} {m}\n{' '.join(map(str, g))}\n{' '.join(map(str, p))}"]


# ---------------------------------------------------------------------------------------------
# 6. Power modulo m
# ---------------------------------------------------------------------------------------------

_POW_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return (a ** b) % m, computed by repeated squaring (0 ** 0 counts as 1).
        def solve(a: int, b: int, m: int) -> int:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            t = int(data[0])
            out = []
            for k in range(t):
                a, b, m = int(data[1 + 3 * k]), int(data[2 + 3 * k]), int(data[3 + 3 * k])
                out.append(str(solve(a, b, m)))
            print("\\n".join(out))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return (a ^ b) % m, computed by repeated squaring (0 ^ 0 counts as 1).
        long long solve(long long a, long long b, long long m) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int t;
            cin >> t;
            while (t--) {
                long long a, b, m;
                cin >> a >> b >> m;
                cout << solve(a, b, m) << '\\n';
            }
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return (a ^ b) % m, computed by repeated squaring (0 ^ 0 counts as 1).
            static long solve(long a, long b, long m) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int t = nextInt();
                StringBuilder sb = new StringBuilder();
                while (t-- > 0) {
                    long a = nextLong(), b = nextLong(), m = nextLong();
                    sb.append(solve(a, b, m)).append('\\n');
                }
                System.out.print(sb);
            }
        }
    """,
}

_POW_S, _POW_X = _progs(
    _POW_T,
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    body={
        "python": """
            a %= m
            result = 1 % m  # handles m == 1, where every answer is 0
            while b:
                if b & 1:
                    result = result * a % m
                a = a * a % m
                b >>= 1
            return result
        """,
        "cpp": """
            a %= m;  // now a < m <= 2e9, so a * a fits in 64 bits
            long long result = 1 % m;
            while (b > 0) {
                if (b & 1) result = result * a % m;
                a = a * a % m;
                b >>= 1;
            }
            return result;
        """,
        "java": """
            a %= m;  // now a < m <= 2e9, so a * a fits in 64 bits
            long result = 1 % m;
            while (b > 0) {
                if ((b & 1) == 1) result = result * a % m;
                a = a * a % m;
                b >>= 1;
            }
            return result;
        """,
    },
)


def _pow_big():
    rnd = random.Random(1406)
    t = 5_000
    rows = []
    for _ in range(t):
        rows.append(f"{rnd.randint(0, 10**18)} {rnd.randint(10**17, 10**18)} {rnd.randint(1, 2 * 10**9)}")
    return [f"{t}\n" + "\n".join(rows)]


# ---------------------------------------------------------------------------------------------
# 7. GCD and LCM of a batch
# ---------------------------------------------------------------------------------------------

_GL_T = {
    "python": """
        import sys

        MOD = 1_000_000_007

        <<HELPERS>>

        # Return (gcd of all values, lcm of all values modulo 1_000_000_007).
        def solve(a: list[int]) -> tuple[int, int]:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            a = [int(x) for x in data[1 : 1 + n]]
            g, l = solve(a)
            print(g, l)


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        const long long MOD = 1000000007LL;

        <<HELPERS>>

        // Return {gcd of all values, lcm of all values modulo 1000000007}.
        pair<long long, long long> solve(const vector<int>& a) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<int> a(n);
            for (auto& x : a) cin >> x;
            auto [g, l] = solve(a);
            cout << g << ' ' << l << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            static final long MOD = 1_000_000_007L;

            <<JIO>>

            <<HELPERS>>

            // Return {gcd of all values, lcm of all values modulo 1000000007}.
            static long[] solve(int[] a) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                int[] a = new int[n];
                for (int i = 0; i < n; i++) a[i] = nextInt();
                long[] ans = solve(a);
                System.out.println(ans[0] + " " + ans[1]);
            }
        }
    """,
}

_GL_S, _GL_X = _progs(
    _GL_T,
    default={"python": "return (0, 0)", "cpp": "return {0, 0};", "java": "return new long[] {0, 0};"},
    helpers={
        "java": """
            static long gcd(long x, long y) {
                while (y != 0) {
                    long t = x % y;
                    x = y;
                    y = t;
                }
                return x;
            }
        """,
    },
    body={
        "python": """
            from math import gcd, isqrt

            g = 0
            for x in a:
                g = gcd(g, x)
            limit = max(a) + 1
            # spf[x] = smallest prime factor of x. Assign larger primes first so smaller ones overwrite them.
            spf = list(range(limit))
            small = [p for p in range(2, isqrt(limit) + 1) if all(p % q for q in range(2, isqrt(p) + 1))]
            for p in reversed(small):
                spf[p * p :: p] = [p] * len(range(p * p, limit, p))
            best: dict[int, int] = {}  # prime -> highest exponent seen in any value
            for x in set(a):
                while x > 1:
                    p, e = spf[x], 0
                    while x % p == 0:
                        x //= p
                        e += 1
                    if e > best.get(p, 0):
                        best[p] = e
            l = 1
            for p, e in best.items():
                l = l * pow(p, e, MOD) % MOD
            return (g, l)
        """,
        "cpp": """
            long long g = 0;
            int limit = *max_element(a.begin(), a.end()) + 1;
            for (int x : a) g = gcd(g, (long long)x);
            vector<int> spf(limit, 0);  // smallest prime factor
            for (int i = 2; i < limit; i++)
                if (!spf[i])
                    for (int j = i; j < limit; j += i)
                        if (!spf[j]) spf[j] = i;
            vector<int> best(limit, 0);  // highest exponent of each prime seen in any value
            for (int x : a) {
                while (x > 1) {
                    int p = spf[x], e = 0;
                    while (x % p == 0) {
                        x /= p;
                        e++;
                    }
                    best[p] = max(best[p], e);
                }
            }
            long long l = 1;
            for (int p = 2; p < limit; p++)
                for (int e = 0; e < best[p]; e++) l = l * p % MOD;
            return {g, l};
        """,
        "java": """
            long g = 0;
            int limit = 2;
            for (int x : a) {
                g = gcd(g, x);
                limit = Math.max(limit, x + 1);
            }
            int[] spf = new int[limit];  // smallest prime factor
            for (int i = 2; i < limit; i++)
                if (spf[i] == 0)
                    for (int j = i; j < limit; j += i)
                        if (spf[j] == 0) spf[j] = i;
            int[] best = new int[limit];  // highest exponent of each prime seen in any value
            for (int v : a) {
                int x = v;
                while (x > 1) {
                    int p = spf[x], e = 0;
                    while (x % p == 0) {
                        x /= p;
                        e++;
                    }
                    best[p] = Math.max(best[p], e);
                }
            }
            long l = 1;
            for (int p = 2; p < limit; p++)
                for (int e = 0; e < best[p]; e++) l = l * p % MOD;
            return new long[] {g, l};
        """,
    },
)


def _gl_big():
    rnd = random.Random(1407)
    n = 35_000
    a = [rnd.randint(1, 10**6) for _ in range(n)]
    b = [720720] * (n // 2) + [999983]  # many equal values, then one large prime
    return [f"{n}\n{' '.join(map(str, a))}", f"{len(b)}\n{' '.join(map(str, b))}"]


# ---------------------------------------------------------------------------------------------
# 8. Count primes up to n
# ---------------------------------------------------------------------------------------------

_PRIMES_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return how many primes are <= n.
        def solve(n: int) -> int:
            <<BODY>>


        def main() -> None:
            n = int(sys.stdin.read().split()[0])
            print(solve(n))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return how many primes are <= n.
        int solve(int n) {
            <<BODY>>
        }

        int main() {
            int n;
            cin >> n;
            cout << solve(n) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return how many primes are <= n.
            static int solve(int n) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                System.out.println(solve(n));
            }
        }
    """,
}

_PRIMES_S, _PRIMES_X = _progs(
    _PRIMES_T,
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    body={
        "python": """
            if n < 2:
                return 0
            is_prime = bytearray([1]) * (n + 1)
            is_prime[0] = is_prime[1] = 0
            p = 2
            while p * p <= n:
                if is_prime[p]:
                    # Cross out p*p, p*p + p, ...; smaller multiples were crossed out by smaller primes.
                    is_prime[p * p :: p] = bytes(len(range(p * p, n + 1, p)))
                p += 1
            return is_prime.count(1)
        """,
        "cpp": """
            if (n < 2) return 0;
            vector<bool> composite(n + 1, false);
            int count = 0;
            for (long long p = 2; p <= n; p++) {
                if (composite[p]) continue;
                count++;
                for (long long q = p * p; q <= n; q += p) composite[q] = true;
            }
            return count;
        """,
        "java": """
            if (n < 2) return 0;
            boolean[] composite = new boolean[n + 1];
            int count = 0;
            for (long p = 2; p <= n; p++) {
                if (composite[(int) p]) continue;
                count++;
                for (long q = p * p; q <= n; q += p) composite[(int) q] = true;
            }
            return count;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 9. Happy numbers
# ---------------------------------------------------------------------------------------------

_HAPPY_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return True if repeatedly replacing x by the sum of the squares of its digits reaches 1.
        def solve(x: int) -> bool:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            t = int(data[0])
            print("\\n".join("YES" if solve(int(v)) else "NO" for v in data[1 : 1 + t]))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return true if repeatedly replacing x by the sum of the squares of its digits reaches 1.
        bool solve(long long x) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int t;
            cin >> t;
            while (t--) {
                long long x;
                cin >> x;
                cout << (solve(x) ? "YES" : "NO") << '\\n';
            }
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return true if repeatedly replacing x by the sum of the squares of its digits reaches 1.
            static boolean solve(long x) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int t = nextInt();
                StringBuilder sb = new StringBuilder();
                while (t-- > 0) sb.append(solve(nextLong()) ? "YES" : "NO").append('\\n');
                System.out.print(sb);
            }
        }
    """,
}

_HAPPY_S, _HAPPY_X = _progs(
    _HAPPY_T,
    default={"python": "return False", "cpp": "return false;", "java": "return false;"},
    helpers={
        "python": """
            def digit_square_sum(x: int) -> int:
                total = 0
                while x:
                    x, d = divmod(x, 10)
                    total += d * d
                return total
        """,
        "cpp": """
            long long digitSquareSum(long long x) {
                long long total = 0;
                for (; x > 0; x /= 10) total += (x % 10) * (x % 10);
                return total;
            }
        """,
        "java": """
            static long digitSquareSum(long x) {
                long total = 0;
                for (; x > 0; x /= 10) total += (x % 10) * (x % 10);
                return total;
            }
        """,
    },
    body={
        "python": """
            # Floyd's tortoise and hare: the chain either reaches 1 (which maps to itself) or loops.
            slow, fast = x, digit_square_sum(x)
            while fast != 1 and slow != fast:
                slow = digit_square_sum(slow)
                fast = digit_square_sum(digit_square_sum(fast))
            return fast == 1
        """,
        "cpp": """
            // Floyd's tortoise and hare: the chain either reaches 1 (which maps to itself) or loops.
            long long slow = x, fast = digitSquareSum(x);
            while (fast != 1 && slow != fast) {
                slow = digitSquareSum(slow);
                fast = digitSquareSum(digitSquareSum(fast));
            }
            return fast == 1;
        """,
        "java": """
            // Floyd's tortoise and hare: the chain either reaches 1 (which maps to itself) or loops.
            long slow = x, fast = digitSquareSum(x);
            while (fast != 1 && slow != fast) {
                slow = digitSquareSum(slow);
                fast = digitSquareSum(digitSquareSum(fast));
            }
            return fast == 1;
        """,
    },
)


def _happy_big():
    rnd = random.Random(1409)
    t = 10_000
    return [f"{t}\n" + "\n".join(str(rnd.randint(1, 10**18)) for _ in range(t))]


# ---------------------------------------------------------------------------------------------
# 10. Roman numerals both ways
# ---------------------------------------------------------------------------------------------

_ROMAN_T = {
    "python": """
        import sys

        <<HELPERS>>

        # If token is a decimal number, return its Roman numeral; if it is a Roman numeral, return its value
        # as a decimal string.
        def solve(token: str) -> str:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            t = int(data[0])
            print("\\n".join(solve(tok) for tok in data[1 : 1 + t]))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // If token is a decimal number, return its Roman numeral; if it is a Roman numeral, return its value
        // as a decimal string.
        string solve(const string& token) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int t;
            cin >> t;
            while (t--) {
                string tok;
                cin >> tok;
                cout << solve(tok) << '\\n';
            }
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // If token is a decimal number, return its Roman numeral; if it is a Roman numeral, return its value
            // as a decimal string.
            static String solve(String token) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int t = nextInt();
                StringBuilder sb = new StringBuilder();
                while (t-- > 0) sb.append(solve(next())).append('\\n');
                System.out.print(sb);
            }
        }
    """,
}

_ROMAN_S, _ROMAN_X = _progs(
    _ROMAN_T,
    default={"python": 'return ""', "cpp": 'return "";', "java": 'return "";'},
    helpers={
        "python": """
            VALUES = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
            SYMBOLS = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
            LETTER = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        """,
        "cpp": """
            const int VALUES[13] = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
            const string SYMBOLS[13] = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};

            int letterValue(char c) {
                switch (c) {
                    case 'I': return 1;
                    case 'V': return 5;
                    case 'X': return 10;
                    case 'L': return 50;
                    case 'C': return 100;
                    case 'D': return 500;
                    default: return 1000;
                }
            }
        """,
        "java": """
            static final int[] VALUES = {1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1};
            static final String[] SYMBOLS = {"M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"};

            static int letterValue(char c) {
                switch (c) {
                    case 'I': return 1;
                    case 'V': return 5;
                    case 'X': return 10;
                    case 'L': return 50;
                    case 'C': return 100;
                    case 'D': return 500;
                    default: return 1000;
                }
            }
        """,
    },
    body={
        "python": """
            if token.isdigit():
                n = int(token)
                parts = []
                for value, symbol in zip(VALUES, SYMBOLS):  # greedy: biggest symbol that still fits
                    while n >= value:
                        parts.append(symbol)
                        n -= value
                return "".join(parts)
            total = 0
            for i, ch in enumerate(token):
                v = LETTER[ch]
                # A smaller letter before a bigger one is subtracted (the I in IX).
                if i + 1 < len(token) and v < LETTER[token[i + 1]]:
                    total -= v
                else:
                    total += v
            return str(total)
        """,
        "cpp": """
            if (isdigit((unsigned char)token[0])) {
                int n = stoi(token);
                string out;
                for (int k = 0; k < 13; k++)  // greedy: biggest symbol that still fits
                    while (n >= VALUES[k]) {
                        out += SYMBOLS[k];
                        n -= VALUES[k];
                    }
                return out;
            }
            int total = 0;
            for (int i = 0; i < (int)token.size(); i++) {
                int v = letterValue(token[i]);
                if (i + 1 < (int)token.size() && v < letterValue(token[i + 1])) total -= v;  // like the I in IX
                else total += v;
            }
            return to_string(total);
        """,
        "java": """
            if (Character.isDigit(token.charAt(0))) {
                int n = Integer.parseInt(token);
                StringBuilder out = new StringBuilder();
                for (int k = 0; k < 13; k++)  // greedy: biggest symbol that still fits
                    while (n >= VALUES[k]) {
                        out.append(SYMBOLS[k]);
                        n -= VALUES[k];
                    }
                return out.toString();
            }
            int total = 0;
            for (int i = 0; i < token.length(); i++) {
                int v = letterValue(token.charAt(i));
                if (i + 1 < token.length() && v < letterValue(token.charAt(i + 1))) total -= v;  // like the I in IX
                else total += v;
            }
            return Integer.toString(total);
        """,
    },
)


def _to_roman(n: int) -> str:
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"),
            (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for v, s in vals:
        while n >= v:
            out += s
            n -= v
    return out


def _roman_big():
    rnd = random.Random(1410)
    toks = []
    for n in range(1, 4000):
        toks.append(str(n) if rnd.random() < 0.5 else _to_roman(n))
    rnd.shuffle(toks)
    return [f"{len(toks)}\n" + "\n".join(toks)]


# ---------------------------------------------------------------------------------------------
# 11. Sweets by scores (two passes)
# ---------------------------------------------------------------------------------------------

_SWEETS_S, _SWEETS_X = _progs(
    _array_templates(
        "Return the fewest sweets in total so every child gets one and beats each lower-scoring neighbour.",
        "int", "long long", "long",
        "print(solve(a))",
        "cout << solve(a) << '\\n';",
        "System.out.println(solve(a));",
    ),
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    body={
        "python": """
            n = len(a)
            give = [1] * n
            for i in range(1, n):  # left neighbour rule
                if a[i] > a[i - 1]:
                    give[i] = give[i - 1] + 1
            for i in range(n - 2, -1, -1):  # right neighbour rule, keeping the left one satisfied
                if a[i] > a[i + 1] and give[i] <= give[i + 1]:
                    give[i] = give[i + 1] + 1
            return sum(give)
        """,
        "cpp": """
            int n = a.size();
            vector<long long> give(n, 1);
            for (int i = 1; i < n; i++)  // left neighbour rule
                if (a[i] > a[i - 1]) give[i] = give[i - 1] + 1;
            for (int i = n - 2; i >= 0; i--)  // right neighbour rule, keeping the left one satisfied
                if (a[i] > a[i + 1]) give[i] = max(give[i], give[i + 1] + 1);
            return accumulate(give.begin(), give.end(), 0LL);
        """,
        "java": """
            int n = a.length;
            long[] give = new long[n];
            Arrays.fill(give, 1);
            for (int i = 1; i < n; i++)  // left neighbour rule
                if (a[i] > a[i - 1]) give[i] = give[i - 1] + 1;
            for (int i = n - 2; i >= 0; i--)  // right neighbour rule, keeping the left one satisfied
                if (a[i] > a[i + 1]) give[i] = Math.max(give[i], give[i + 1] + 1);
            long total = 0;
            for (long g : give) total += g;
            return total;
        """,
    },
)


def _sweets_big():
    rnd = random.Random(1411)
    n = 40_000
    up_down = list(range(1, n // 2 + 1)) + list(range(n // 2, 0, -1))
    rand = [rnd.randint(1, 9) for _ in range(n)]
    return [f"{n}\n{' '.join(map(str, up_down))}", f"{n}\n{' '.join(map(str, rand))}"]


# ---------------------------------------------------------------------------------------------
# 12. Fewest fuel stops
# ---------------------------------------------------------------------------------------------

_FUEL_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the fewest refuelling stops needed to drive `dest` km starting with `start` litres, or -1.
        # stations[i] = (km marker, litres available); markers are increasing.
        def solve(dest: int, start: int, stations: list[tuple[int, int]]) -> int:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            dest, start, n = int(data[0]), int(data[1]), int(data[2])
            stations = [(int(data[3 + 2 * i]), int(data[4 + 2 * i])) for i in range(n)]
            print(solve(dest, start, stations))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the fewest refuelling stops needed to drive `dest` km starting with `start` litres, or -1.
        // stations[i] = {km marker, litres available}; markers are increasing.
        int solve(long long dest, long long start, const vector<pair<long long, long long>>& stations) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            long long dest, start;
            int n;
            cin >> dest >> start >> n;
            vector<pair<long long, long long>> stations(n);
            for (auto& [pos, litres] : stations) cin >> pos >> litres;
            cout << solve(dest, start, stations) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the fewest refuelling stops needed to drive `dest` km starting with `start` litres, or -1.
            // pos[i], litres[i]: the i-th station's km marker (increasing) and the litres it offers.
            static int solve(long dest, long start, long[] pos, long[] litres) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                long dest = nextLong(), start = nextLong();
                int n = nextInt();
                long[] pos = new long[n], litres = new long[n];
                for (int i = 0; i < n; i++) {
                    pos[i] = nextLong();
                    litres[i] = nextLong();
                }
                System.out.println(solve(dest, start, pos, litres));
            }
        }
    """,
}

_FUEL_S, _FUEL_X = _progs(
    _FUEL_T,
    default={"python": "return -1", "cpp": "return -1;", "java": "return -1;"},
    body={
        "python": """
            import heapq

            passed: list[int] = []  # max-heap (negated) of litres at stations we drove past without stopping
            reach = start  # how far the fuel taken so far gets us
            stops = 0
            i = 0
            while reach < dest:
                while i < len(stations) and stations[i][0] <= reach:
                    heapq.heappush(passed, -stations[i][1])
                    i += 1
                if not passed:
                    return -1  # nothing left to take and we can't reach the next station
                reach += -heapq.heappop(passed)  # "go back in time" and stop at the biggest one
                stops += 1
            return stops
        """,
        "cpp": """
            priority_queue<long long> passed;  // litres at stations we drove past without stopping
            long long reach = start;
            int stops = 0;
            size_t i = 0;
            while (reach < dest) {
                while (i < stations.size() && stations[i].first <= reach) passed.push(stations[i++].second);
                if (passed.empty()) return -1;
                reach += passed.top();  // stop at the biggest station we could have used
                passed.pop();
                stops++;
            }
            return stops;
        """,
        "java": """
            PriorityQueue<Long> passed = new PriorityQueue<>(Collections.reverseOrder());  // litres we drove past
            long reach = start;
            int stops = 0, i = 0;
            while (reach < dest) {
                while (i < pos.length && pos[i] <= reach) passed.add(litres[i++]);
                if (passed.isEmpty()) return -1;
                reach += passed.poll();  // stop at the biggest station we could have used
                stops++;
            }
            return stops;
        """,
    },
)


def _fuel_big():
    rnd = random.Random(1412)
    out = []
    for gap_max in (2000, 900):
        n = 15_000
        pos = sorted(rnd.sample(range(1, 10**7), n))
        lit = [rnd.randint(1, gap_max) for _ in range(n)]
        dest = 10**7
        out.append(f"{dest} {pos[0]} {n}\n" + "\n".join(f"{p} {l}" for p, l in zip(pos, lit)))
    return out


PROBLEMS = [
    problem(
        id="river-stones-can-reach-end",
        title="Can you cross the stepping stones?",
        difficulty="easy",
        track="dsa",
        patterns=["greedy", "arrays"],
        related=["algo-greedy-basics"],
        statement="""
            A row of `n` stepping stones crosses a stream. You start on stone `0`. The number written on stone `i`
            says how far you may jump from it: from stone `i` you can land on any stone from `i + 1` up to
            `i + a[i]` (a `0` means you can't jump from that stone at all).

            Print `YES` if you can reach the last stone, stone `n - 1`, and `NO` otherwise.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]`.",
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ a[i] ≤ 10^5"],
        hints=[
            "You don't need to know *how* you get somewhere, only the furthest stone you could possibly be on.",
            "Walk the stones from left to right and keep `far`, the furthest index reachable so far.",
            "If you ever arrive at an index `i > far`, you're stuck. Otherwise update `far = max(far, i + a[i])`.",
        ],
        approach="""
            Keep one number, `far`: the furthest stone reachable using the stones seen so far. Scan `i = 0..n-1`. If
            `i > far`, stone `i` can't be reached, and since every jump moves forward, no later stone can be reached
            either: answer `NO`. Otherwise stone `i` is reachable, so everything up to `i + a[i]` is reachable too:
            set `far = max(far, i + a[i])`. If the scan finishes, every stone (the last included) is reachable.

            Why is this enough? The reachable stones always form a prefix `0..far`: if you can reach stone `j` you
            can also reach any stone between your last take-off point and `j`, because a jump may be any length up
            to the limit. So tracking only the end of that prefix loses nothing.

            One pass, **O(n) time and O(1) space**. The trap is trying every jump length with recursion or BFS,
            which is `O(n · max a)` and far too slow here.
        """,
        complexity="O(n) time, O(1) space",
        starter=_REACH_S,
        solution=_REACH_X,
        tests=[
            "6\n2 0 3 0 0 1",
            "5\n2 1 0 0 4",
            "6\n1 2 0 1 0 3",
            "1\n0",
            "2\n0 5",
            "2\n1 0",
            "4\n3 0 0 0",
            "7\n1 1 1 1 1 1 1",
            "6\n4 0 0 0 0 1",
            "8\n2 0 2 0 2 0 1 0",
            "5\n0 1 1 1 1",
        ],
        big=_stones_big,
    ),
    problem(
        id="river-stones-fewest-jumps",
        title="Fewest jumps across the stones",
        difficulty="medium",
        track="dsa",
        patterns=["greedy", "arrays", "bfs"],
        related=["algo-greedy-basics", "algo-greedy-arrays"],
        statement="""
            The same stepping stones: from stone `i` you may land on any stone from `i + 1` up to `i + a[i]`. This
            time a race is on, and every jump costs time.

            Print the **fewest jumps** needed to get from stone `0` to stone `n - 1`, or `-1` if the last stone can't
            be reached. If there is only one stone, you're already there: the answer is `0`.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]`.",
        output_format="Print the fewest number of jumps, or `-1`.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ a[i] ≤ 10^5"],
        hints=[
            "Think of it as BFS: stones reachable with 1 jump, then with 2 jumps, and so on. Each layer is a contiguous range of stones.",
            "While you scan the current layer (up to `end`), keep `far`: the furthest stone the *next* jump could reach from anywhere in this layer.",
            "When the scan reaches `end`, take one more jump and set `end = far`. If `far` didn't move past `end`, you're stuck.",
        ],
        approach="""
            Breadth-first search on this graph would work, but its layers have a simple shape: the stones
            reachable with at most `k` jumps always form a prefix `0..end_k`. So we can run BFS with just two
            numbers.

            Scan `i` from `0` to `n - 2`, keeping `end` (last stone reachable with the current number of jumps) and
            `far` (furthest stone reachable with one more jump from any stone up to `i`). Update
            `far = max(far, i + a[i])`. When `i == end`, every stone of the current layer has been considered, so
            we must jump again: `jumps += 1`, `end = far`. If at that moment `far <= i`, no stone beyond `i` can be
            reached: return `-1`. Stop early once `end >= n - 1`.

            Each layer extends as far as any stone in it allows, which is exactly what BFS would find, so `jumps`
            is the minimum. The loop stops before the last stone, because jumping *from* it is never needed.

            **O(n) time, O(1) space.** A common bug is looping through `n - 1` inclusive, which counts one jump too
            many when the last layer ends exactly on the last stone.
        """,
        complexity="O(n) time, O(1) space",
        starter=_HOPS_S,
        solution=_HOPS_X,
        tests=[
            "7\n2 4 1 1 1 2 1",
            "5\n1 1 0 2 1",
            "1\n0",
            "2\n1 0",
            "2\n0 3",
            "6\n5 0 0 0 0 0",
            "6\n1 1 1 1 1 1",
            "8\n3 1 1 4 1 1 1 1",
            "6\n2 3 0 0 1 9",
            "5\n4 1 1 0 0",
            "9\n1 3 1 1 2 1 0 3 0",
        ],
        big=_stones_big,
    ),
    problem(
        id="ring-road-pump-start",
        title="Where to start on a ring road",
        difficulty="medium",
        track="dsa",
        patterns=["greedy", "arrays"],
        related=["algo-greedy-arrays"],
        statement="""
            A delivery scooter must do one full loop of a ring road with `n` fuel pumps, numbered `0` to `n - 1` in
            the driving direction. At pump `i` the rider can fill `fuel[i]` litres, and driving from pump `i` to the
            next pump (pump `0` after pump `n - 1`) burns `need[i]` litres. The tank starts empty and is big enough
            for any amount.

            The rider picks one pump to start at, fills up there, and drives round, filling at every pump on the
            way. The tank must never go below zero on any stretch. Print the **smallest** index of a pump from
            which the full loop (back to the starting pump) is possible, or `-1` if no start works.
        """,
        input_format="""
            The first line has `n`. The second line has `fuel[0] … fuel[n-1]`. The third line has
            `need[0] … need[n-1]`.
        """,
        output_format="Print the smallest valid starting index, or `-1`.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ fuel[i], need[i] ≤ 10^4"],
        hints=[
            "If the total fuel is less than the total need, no start can work. Is the converse true?",
            "Suppose you start at pump `s` and first run dry on the stretch after pump `i`. What does that tell you about starting at any pump between `s` and `i`?",
            "Scan once, keeping a running tank from the current candidate start. When it goes negative after pump `i`, make `i + 1` the new candidate and reset the tank.",
        ],
        approach="""
            Let `gain[i] = fuel[i] - need[i]`. Two facts give a one-pass greedy.

            **Fact 1.** If `sum(gain) < 0`, no start works. If `sum(gain) >= 0`, some start works.

            **Fact 2.** If you start at `s` and the tank first goes negative after pump `i`, then *no* pump in
            `s..i` is a valid start. Starting later at some `k` in that range means arriving at `k` with a tank of
            zero instead of the non-negative amount you had when passing `k` from `s`, so you're no better off
            and still fail at `i`.

            So scan `i = 0..n-1` with a running `tank`: add `gain[i]`; if `tank < 0`, set `start = i + 1` and
            `tank = 0`. At the end, if the total is non-negative, `start` is valid (the part after `start` never
            dips, and the total covers the wrap-around). By Fact 2, every index before `start` was ruled out, so it
            is also the **smallest** valid start.

            **O(n) time, O(1) space**, versus `O(n²)` for simulating every start. Use 64-bit totals in C++ and
            Java if you raise the limits.
        """,
        complexity="O(n) time, O(1) space",
        starter=_RING_S,
        solution=_RING_X,
        tests=[
            "4\n3 1 6 2\n4 3 1 2",
            "3\n2 2 2\n3 2 2",
            "1\n0\n0",
            "1\n5\n7",
            "3\n4 4 4\n4 4 4",
            "5\n0 0 0 0 10\n2 2 2 2 2",
            "5\n10 0 0 0 0\n2 2 2 2 3",
            "6\n1 5 1 1 6 2\n2 1 4 3 1 2",
            "4\n0 0 9 0\n1 1 1 6",
            "2\n1 3\n3 1",
        ],
        big=_ring_big,
    ),
    problem(
        id="letter-zones-cut-sizes",
        title="Cut a string into letter-private zones",
        difficulty="medium",
        track="dsa",
        patterns=["greedy", "strings", "intervals"],
        related=["algo-greedy-intervals", "algo-greedy-basics"],
        statement="""
            A courier company writes the route code of a day's parcels as one long string of lowercase letters, one
            letter per parcel (the letter is the area). It wants to split the day into **as many consecutive
            batches as possible** so that every area appears in **only one** batch.

            Cut the string into the largest possible number of consecutive pieces such that each letter occurs in at
            most one piece. Print the number of pieces and their lengths from left to right.
        """,
        input_format="A single string of lowercase letters.",
        output_format="""
            The first line has the number of pieces. The second line has their lengths, left to right, separated by
            spaces.
        """,
        constraints=["1 ≤ length ≤ 2·10^5"],
        hints=[
            "The first piece must contain every occurrence of the first letter. So where's the earliest place it could end?",
            "Record the last position of every letter first.",
            "Walk left to right, stretching the current piece's end to `max(end, last[ch])`. When the index reaches `end`, cut there.",
        ],
        approach="""
            First record `last[ch]`, the final index of each letter. Then scan with `start` and `end` for the
            current piece: at index `i`, extend `end = max(end, last[s[i]])`, because this piece must contain every
            later copy of `s[i]`. When `i == end`, every letter inside the piece has all its copies inside: cut,
            record `end - start + 1`, and begin a new piece at `i + 1`.

            Why is this the maximum number of pieces? Each cut is placed at the **earliest** position where a cut is
            legal: any earlier cut would separate two copies of some letter seen so far. Cutting as early as
            possible leaves the most room for later cuts, and an exchange argument shows that any valid cutting can
            only have its cuts at a subset of these positions.

            Two passes, **O(n) time and O(1) extra space** (26 letters). A common slip is cutting when the current
            letter's own last position is reached, forgetting that an earlier letter in the piece may end later.
        """,
        complexity="O(n) time, O(1) extra space",
        starter=_ZONES_S,
        solution=_ZONES_X,
        tests=[
            "abacdcfgfhh",
            "zyxxyz",
            "q",
            "abcdef",
            "aaaa",
            "abba",
            "abcabcxyzzyx",
            "kmkpqrqpstts",
            "aabbccaaddee",
            "mumbaipune",
        ],
        big=_zones_big,
    ),
    problem(
        id="snack-packets-for-kids",
        title="Snack packets for hungry children",
        difficulty="easy",
        track="dsa",
        patterns=["greedy", "sorting", "two-pointers"],
        related=["algo-greedy-basics"],
        statement="""
            After a school cricket match, `n` children wait for snacks. Child `i` is happy only with a packet of size
            **at least** `appetite[i]`. There are `m` packets with sizes `packets[j]`. Each child gets at most one
            packet and each packet goes to at most one child.

            Print the largest number of children who can be made happy.
        """,
        input_format="""
            The first line has `n` and `m`. The second line has the `n` appetites. The third line has the `m` packet
            sizes.
        """,
        output_format="Print one integer: the most children that can be made happy.",
        constraints=["1 ≤ n, m ≤ 10^5", "1 ≤ appetite[i], packets[j] ≤ 10^9"],
        hints=[
            "Should the smallest packet go to the hungriest child or the least hungry one?",
            "Sort both lists. A packet that can't satisfy the least hungry waiting child can't satisfy anyone: skip it.",
            "Use two pointers: walk the packets from small to large and give a packet to the next child whenever it is big enough.",
        ],
        approach="""
            Sort the appetites and the packets. Walk through the packets from smallest to largest while a pointer
            `fed` marks the least hungry child not yet served. If the packet is at least `appetite[fed]`, give it
            to that child and move `fed` on; otherwise the packet is too small for every remaining child (they're
            all at least as hungry), so it's wasted.

            Why is this optimal? Serving the least hungry children first is never worse: if some optimal plan
            serves a hungrier child instead, swapping them keeps the plan valid. And using the smallest packet that
            works saves the bigger packets for the hungrier children who need them. These exchange arguments are
            the usual way to prove a greedy rule.

            Sorting dominates: **O(n log n + m log m) time**, O(1) extra space beyond the sort. A common mistake
            is matching hungriest child with biggest packet and then giving up when that fails, which can leave
            smaller children unfed.
        """,
        complexity="O(n log n + m log m) time",
        starter=_SNACK_S,
        solution=_SNACK_X,
        tests=[
            "3 4\n5 2 8\n1 6 3 2",
            "2 2\n4 4\n3 3",
            "1 1\n7\n7",
            "1 3\n10\n1 2 3",
            "4 1\n1 1 1 1\n100",
            "5 5\n1 2 3 4 5\n5 4 3 2 1",
            "4 6\n9 9 9 1\n8 8 8 8 8 10",
            "3 3\n1000000000 1 500\n499 999999999 2",
            "6 4\n2 2 2 3 3 3\n3 3 2 1",
        ],
        big=_snack_big,
    ),
    problem(
        id="huge-power-remainder",
        title="Remainder of a huge power",
        difficulty="medium",
        track="dsa",
        patterns=["math", "bitmask"],
        related=["algo-math-number"],
        statement="""
            A cryptography club's warm-up: given `a`, `b` and `m`, compute `a^b mod m`. The exponent can be as large
            as `10^18`, so multiplying `a` by itself `b` times is out of the question.

            Answer `t` such questions. By convention `a^0 = 1` for every `a` (including `0`), and every number
            `mod 1` is `0`.
        """,
        input_format="The first line has `t`. Each of the next `t` lines has `a`, `b` and `m`.",
        output_format="Print `t` lines: `a^b mod m` for each question.",
        constraints=["1 ≤ t ≤ 2·10^4", "0 ≤ a, b ≤ 10^18", "1 ≤ m ≤ 2·10^9"],
        hints=[
            "`a^b` with `b` even is `(a^(b/2))²`. With `b` odd it's `a · a^(b-1)`. How many steps does that take?",
            "Reduce `a` modulo `m` first, and take `mod m` after every multiplication so numbers stay small.",
            "Iteratively: look at the bits of `b` from lowest to highest, squaring `a` each step and multiplying it into the result when the bit is 1. Start the result at `1 % m`.",
        ],
        approach="""
            Write `b` in binary. `a^b` is the product of `a^(2^k)` over the bits `k` that are set in `b`. And
            `a^(2^(k+1)) = (a^(2^k))²`, so all the needed powers come from repeated squaring.

            The loop: reduce `a %= m`, set `result = 1 % m`, then while `b > 0`: if the lowest bit of `b` is 1,
            `result = result · a mod m`; then `a = a · a mod m` and `b >>= 1`. That's about `log₂ b ≤ 60`
            iterations per question, so `t = 2·10^4` questions need around a million multiplications.

            Taking `mod m` after every product is valid because `(x · y) mod m = ((x mod m)(y mod m)) mod m`. With
            `m ≤ 2·10^9`, every factor is below `m`, so a product is below `4·10^18` and fits in a signed 64-bit
            integer. (For bigger `m` you'd need 128-bit multiplication.)

            Traps: starting with `result = 1` gives `1` instead of `0` when `m = 1` and `b = 0`; forgetting to
            reduce `a` first overflows when `a` is near `10^18`.
        """,
        complexity="O(log b) per question",
        starter=_POW_S,
        solution=_POW_X,
        tests=[
            "3\n3 4 7\n2 10 1000\n5 0 13",
            "2\n0 0 9\n7 1 1",
            "1\n0 5 3",
            "3\n1000000000000000000 1000000000000000000 1999999973\n2 62 2000000000\n123456789 2 1000000007",
            "2\n10 18 1000000007\n999999999 999999999 1000000000",
            "4\n2 1 2\n2 0 2\n1 1000000000000000000 5\n6 3 216",
            "3\n17 123456789012345678 1\n4 5 1024\n3 200 2000000000",
        ],
        big=_pow_big,
    ),
    problem(
        id="batch-gcd-and-lcm-mod",
        title="GCD and LCM of a whole batch",
        difficulty="medium",
        track="dsa",
        patterns=["math"],
        related=["algo-math-number"],
        statement="""
            A factory runs `n` machines; machine `i` completes a cycle every `a[i]` seconds, and all start together
            at time `0`. The planner wants two numbers:

            - the **GCD** of all cycle times (the largest tick length that divides every cycle), and
            - the **LCM** of all cycle times (the first moment when all machines finish a cycle together).

            The LCM can be astronomically large, so print it **modulo 1 000 000 007**. The GCD is small, so print
            it exactly.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]`.",
        output_format="Print the GCD, a space, then the LCM modulo `1000000007`.",
        constraints=["1 ≤ n ≤ 5·10^4", "1 ≤ a[i] ≤ 10^6"],
        hints=[
            "GCD is easy: `g = gcd(g, x)` over all values. Why can't you do `l = lcm(l, x) mod p` the same way?",
            "`lcm(x, y) = x·y / gcd(x, y)`, but after taking a remainder you can't take a gcd any more. Think in prime factors instead.",
            "The LCM is the product of `p^e` over primes `p`, where `e` is the **largest** exponent of `p` in any value. Factor quickly with a smallest-prime-factor sieve up to `max(a)`.",
        ],
        approach="""
            **GCD:** fold Euclid's algorithm over the values, starting from `0` (`gcd(0, x) = x`). Each step is
            `O(log)`.

            **LCM:** the exact LCM can have hundreds of thousands of digits, and the usual rule
            `lcm(l, x) = l·x / gcd(l, x)` stops working once `l` is reduced modulo a prime, because the gcd of a
            remainder means nothing. Use prime factorisation instead: if `x = ∏ p^e`, then the LCM is
            `∏ p^(max e)`, taking for each prime the largest exponent among all values.

            Build a smallest-prime-factor table `spf` up to `max(a)` with a sieve, so each value factors in
            `O(log x)` steps by dividing out `spf[x]` repeatedly. Track the best exponent per prime, then multiply
            `p^e` together modulo `1 000 000 007`.

            Total: **O(M log log M + n log M)** for `M = max(a)`. Traps: computing the LCM with 64-bit overflow, or
            reducing modulo `p` and then dividing by a gcd.
        """,
        complexity="O(M log log M + n log M) where M = max value",
        starter=_GL_S,
        solution=_GL_X,
        tests=[
            "3\n4 6 10",
            "4\n12 18 30 42",
            "1\n1",
            "1\n999983",
            "3\n7 7 7",
            "5\n1 1 1 1 1",
            "4\n1000000 999999 999998 999997",
            "6\n2 4 8 16 32 64",
            "5\n6 10 15 21 35",
            "8\n97 89 83 79 73 71 67 61",
        ],
        big=_gl_big,
    ),
    problem(
        id="primes-up-to-limit-count",
        title="How many primes up to a limit",
        difficulty="medium",
        track="dsa",
        patterns=["math"],
        related=["algo-math-number"],
        statement="""
            A maths teacher wants a quick tool for her class: given `n`, how many prime numbers are there that are
            **less than or equal to** `n`? (A prime has exactly two divisors, `1` and itself; `1` is not prime.)
        """,
        input_format="A single integer `n`.",
        output_format="Print the number of primes `≤ n`.",
        constraints=["0 ≤ n ≤ 10^7"],
        hints=[
            "Testing each number by trial division up to its square root is about `n·√n / log n` work: too slow for `10^7`.",
            "Flip it around: instead of asking whether `x` is prime, cross out all multiples of each prime.",
            "Sieve of Eratosthenes: for each `p` with `p·p ≤ n` that is still uncrossed, cross out `p·p, p·p + p, …`. Count what's left from 2 upward.",
        ],
        approach="""
            Use the **sieve of Eratosthenes**. Make a table `is_prime[0..n]`, all true except `0` and `1`. For each `p`
            from `2` while `p·p ≤ n`: if `p` is still marked prime, mark every multiple from `p·p` upward as
            composite. Finally count the true entries.

            Why start at `p·p`? Any smaller multiple `k·p` with `k < p` has a prime factor smaller than `p` and was
            already crossed out. And why stop at `√n`? A composite `x ≤ n` always has a prime factor at most `√x`,
            so it is crossed out by then.

            The total work is `n · Σ 1/p` over primes, which is **O(n log log n)**, practically linear. Memory is one
            byte (or bit) per number: 10 MB for `n = 10^7`. In Python, crossing out with slice assignment
            (`table[p*p::p] = ...`) runs at C speed, while a Python-level inner loop would take many seconds.
            Remember the small cases: `n = 0`, `1` give `0`; `n = 2` gives `1`.
        """,
        complexity="O(n log log n) time, O(n) space",
        starter=_PRIMES_S,
        solution=_PRIMES_X,
        tests=["30", "1", "0", "2", "3", "100", "1000", "65536", "999983", "10000000"],
    ),
    problem(
        id="digit-square-chain-happy",
        title="Does the digit-square chain reach 1?",
        difficulty="easy",
        track="dsa",
        patterns=["math", "two-pointers"],
        related=["algo-math-numbers"],
        statement="""
            Take a positive number, replace it by the **sum of the squares of its digits**, and repeat. For example
            `23 → 4 + 9 = 13 → 1 + 9 = 10 → 1`. Some starting numbers reach `1` (and then stay there); call them
            *lucky*. Others go round a loop forever without touching `1`.

            For each of `t` numbers, print `YES` if it is lucky and `NO` otherwise.
        """,
        input_format="The first line has `t`. Each of the next `t` lines has one number `x`.",
        output_format="Print `t` lines, each `YES` or `NO`.",
        constraints=["1 ≤ t ≤ 10^4", "1 ≤ x ≤ 10^18"],
        hints=[
            "After one step, even a 19-digit number becomes at most `19 · 81 = 1539`. So the chain quickly lives among small numbers, and must eventually repeat.",
            "You need to detect a repeat. A set of numbers seen so far works.",
            "Without extra memory: run a slow pointer (one step) and a fast pointer (two steps). They meet inside the loop, or the fast one reaches 1.",
        ],
        approach="""
            Let `f(x)` be the sum of squared digits. A number with `d` digits maps to at most `81·d`, so after the
            first step every value is below about 1600, and after that it stays below 243. The chain therefore
            enters a cycle sooner or later. Since `f(1) = 1`, reaching `1` means the cycle is `{1}`; otherwise it is
            some other loop that never contains `1`.

            So the job is cycle detection. One clean way is **Floyd's tortoise and hare**: `slow` moves one step,
            `fast` moves two. If `fast` hits `1` the number is lucky; if `slow == fast` first, they met in a loop
            without `1`. A set of seen values works equally well.

            Each chain has only a few dozen steps, and each step costs `O(digits)`, so the total is tiny, about
            **O(t · 20 · 20)**. The usual bug is checking only `slow == fast` and forgetting that both pointers
            sitting on `1` is also a meeting, which you must report as lucky.
        """,
        complexity="O(t · c) where c is a small constant (chain length × digits)",
        starter=_HAPPY_S,
        solution=_HAPPY_X,
        tests=[
            "3\n23\n4\n100",
            "2\n7\n16",
            "1\n1",
            "6\n2\n3\n5\n6\n10\n13",
            "4\n1000000000000000000\n999999999999999999\n31\n44",
            "5\n68\n82\n89\n145\n42",
            "3\n7777777\n123456789\n987654321987654321",
        ],
        big=_happy_big,
    ),
    problem(
        id="roman-numeral-both-ways",
        title="Roman numerals, both directions",
        difficulty="easy",
        track="dsa",
        patterns=["greedy", "strings", "math"],
        related=["algo-math-numbers", "algo-str-basics"],
        statement="""
            A museum labels its items with Roman numerals, but the catalogue uses normal numbers. Write a converter
            that works both ways.

            Roman letters are `I = 1`, `V = 5`, `X = 10`, `L = 50`, `C = 100`, `D = 500`, `M = 1000`, written from
            largest to smallest, except for six subtractive pairs: `IV = 4`, `IX = 9`, `XL = 40`, `XC = 90`,
            `CD = 400`, `CM = 900`. Every number from `1` to `3999` has exactly one standard form, using the fewest
            letters this way.

            Each input token is either a decimal number (convert it to its standard Roman form) or a standard Roman
            numeral (convert it to decimal).
        """,
        input_format="The first line has `t`. Each of the next `t` lines has one token.",
        output_format="Print `t` lines, each the converted token.",
        constraints=["1 ≤ t ≤ 4000", "numbers are between 1 and 3999", "Roman tokens are valid standard numerals for 1 … 3999"],
        hints=[
            "To decimal: add up the letters, but a letter followed by a larger letter is subtracted instead.",
            "To Roman: treat the 13 symbols `M, CM, D, CD, C, XC, L, XL, X, IX, V, IV, I` as coins.",
            "Greedy works: repeatedly write the largest symbol whose value still fits into what's left.",
        ],
        approach="""
            **Roman to decimal.** Scan left to right. Normally add a letter's value; but if the next letter is
            bigger (the `X` before `C` in `XC`), subtract it instead. That handles all six subtractive pairs in one
            rule, in **O(length)**.

            **Decimal to Roman.** List the 13 "symbols" with their values in decreasing order:
            `1000 M, 900 CM, 500 D, 400 CD, 100 C, 90 XC, 50 L, 40 XL, 10 X, 9 IX, 5 V, 4 IV, 1 I`. While the number
            is positive, append the largest symbol that fits and subtract its value. Greedy is correct here because
            each decimal digit is handled independently: the thousands digit becomes `M`s, the hundreds digit becomes
            one of the fixed patterns (`C, CC, CCC, CD, D, DC, …, CM`), and so on, and the greedy choice produces
            exactly those patterns. At most 15 symbols are written.

            Both directions are **O(1)** per token for numbers up to 3999. Common slips: writing `IIII` for 4
            (forgetting the subtractive symbols in the table) and, when parsing, comparing with the *previous*
            letter instead of the next one.
        """,
        complexity="O(length) per token",
        starter=_ROMAN_S,
        solution=_ROMAN_X,
        tests=[
            "4\n14\nXLII\n2025\nCDXLIV",
            "3\n9\nMMMCMXCIX\n400",
            "1\n1",
            "1\nI",
            "6\n3999\n4\n40\n90\n900\n3888",
            "6\nIX\nXC\nCM\nMDCLXVI\nMMXXVI\nDCCCXC",
            "5\n1666\n444\n999\nLXXIV\nCCCXXXIII",
        ],
        big=_roman_big,
    ),
    problem(
        id="sweets-by-neighbour-scores",
        title="Fewest sweets for a row of children",
        difficulty="hard",
        track="dsa",
        patterns=["greedy", "arrays"],
        related=["algo-greedy-arrays"],
        statement="""
            After a quiz, `n` children stand in a row with their scores. The teacher hands out sweets with two rules:

            1. every child gets **at least one** sweet;
            2. a child with a **strictly higher** score than a neighbour standing right next to them gets **more**
               sweets than that neighbour. (Equal scores need nothing special.)

            Print the **fewest** sweets the teacher needs in total.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the scores in row order.",
        output_format="Print one integer: the minimum total number of sweets.",
        constraints=["1 ≤ n ≤ 2·10^5", "0 ≤ score ≤ 10^9", "the answer can exceed 2^31: use 64-bit integers"],
        hints=[
            "Each child has two neighbours, so there are two kinds of constraint: with the left neighbour and with the right neighbour. Try satisfying them one at a time.",
            "Left to right: if a child beats the left neighbour, give them one more than that neighbour, else 1. Now every left rule holds.",
            "Then right to left: if a child beats the right neighbour, raise them to at least one more than that neighbour, without lowering what they already have. The answer is the sum.",
        ],
        approach="""
            Split the rule into "left" constraints (`score[i] > score[i-1]` needs `give[i] > give[i-1]`) and "right"
            constraints (`score[i] > score[i+1]` needs `give[i] > give[i+1]`).

            **Pass 1 (left to right):** `give[i] = give[i-1] + 1` if child `i` beats the left neighbour, else `1`.
            This is the smallest assignment meeting all left constraints: `give[i]` is exactly the length of the
            increasing run ending at `i`.

            **Pass 2 (right to left):** if child `i` beats the right neighbour, set
            `give[i] = max(give[i], give[i+1] + 1)`. Raising a value never breaks a left constraint involving `i`
            as the larger side, and child `i` is processed before `i - 1`, so when we look at `i - 1` its right
            neighbour already has its final value.

            Each final value is `max(increasing run from the left, increasing run from the right)`, and any valid
            plan needs at least that much for each child, so the sum is the minimum. **O(n) time, O(n) space.**
            A tempting single-pass greedy fails on long decreasing runs; and with `n = 2·10^5` a long peak needs
            about `10^10` sweets, so the total overflows 32-bit integers.
        """,
        complexity="O(n) time, O(n) space",
        starter=_SWEETS_S,
        solution=_SWEETS_X,
        tests=[
            "5\n3 5 5 2 1",
            "4\n9 7 8 8",
            "1\n42",
            "2\n1 1",
            "2\n5 3",
            "6\n1 2 3 4 5 6",
            "6\n6 5 4 3 2 1",
            "7\n1 3 5 7 5 3 1",
            "8\n4 4 4 4 4 4 4 4",
            "9\n2 1 2 1 2 1 2 1 2",
            "6\n0 1000000000 0 1000000000 0 1000000000",
        ],
        big=_sweets_big,
    ),
    problem(
        id="highway-fewest-fuel-stops",
        title="Fewest fuel stops on a highway",
        difficulty="hard",
        track="dsa",
        patterns=["greedy", "heap"],
        related=["algo-greedy-heaps"],
        statement="""
            A truck drives east along a highway to a depot `dest` km away. It burns exactly **1 litre per km**, starts
            with `start` litres, and its tank has no upper limit. There are `n` fuel stations along the way; station
            `i` is at km marker `pos[i]` and can give `litres[i]` litres (the truck takes all of it if it stops there).

            The truck can stop at a station only if it reaches it (arriving with exactly 0 litres is fine). Print the
            **fewest stops** needed to reach the depot, or `-1` if it's impossible. Reaching the depot with 0 litres
            left counts as arriving.
        """,
        input_format="""
            The first line has `dest`, `start` and `n`. Each of the next `n` lines has `pos[i]` and `litres[i]`, with
            markers strictly increasing and below `dest`.
        """,
        output_format="Print the fewest number of stops, or `-1`.",
        constraints=["1 ≤ dest ≤ 10^9", "0 ≤ start ≤ 10^9", "0 ≤ n ≤ 10^5", "1 ≤ pos[i] < dest", "1 ≤ litres[i] ≤ 10^9"],
        hints=[
            "Drive as far as the fuel allows. When you'd run dry, which of the stations you *already passed* would you wish you had stopped at?",
            "Always the one with the most fuel. Keep all passed stations in a max-heap.",
            "Loop: push every station within the current reach into the heap; if the reach is still short of `dest`, pop the biggest and add it to the reach (one more stop); if the heap is empty, answer `-1`.",
        ],
        approach="""
            Think of `reach`: how far the fuel taken so far can carry the truck. Initially `reach = start`. All
            stations with `pos ≤ reach` were reachable; we don't decide yet whether to stop at them, we just put
            their litres into a **max-heap**.

            While `reach < dest`, we need one more stop. Among all reachable stations not yet used, the best choice
            is the one with the most litres: whichever stop we add, it only matters how much fuel it gives, and the
            biggest one pushes `reach` furthest, which can only make more stations reachable later. So pop the max,
            add it to `reach`, count a stop, and push any newly reachable stations. If the heap is empty while
            `reach < dest`, the depot can't be reached.

            The order of physical stops doesn't matter, because every chosen station was within reach of fuel
            already taken, so the truck could have stopped there on the way.

            Each station enters and leaves the heap at most once: **O(n log n) time, O(n) space.** A DP over
            (station, stops) is correct but `O(n²)`. Use 64-bit sums: the reach can grow to about `10^14`.
        """,
        complexity="O(n log n) time, O(n) space",
        starter=_FUEL_S,
        solution=_FUEL_X,
        tests=[
            "50 20 3\n10 15\n20 5\n35 40",
            "40 15 2\n20 10\n30 30",
            "10 10 0",
            "10 9 0",
            "100 0 1\n10 100",
            "100 30 4\n10 5\n25 25\n30 5\n60 40",
            "1000000000 1 3\n1 999999999\n2 1\n3 1",
            "30 10 3\n10 10\n20 5\n25 100",
            "60 10 5\n5 20\n10 1\n20 30\n30 1\n40 5",
            "25 5 3\n5 5\n10 5\n15 5",
        ],
        big=_fuel_big,
    ),
]

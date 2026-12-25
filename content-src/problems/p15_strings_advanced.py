"""Advanced string techniques: prefix function, Z-function, rolling hashes and tries. All statements, stories and tests are original."""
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
        in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in), 1 << 16));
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


def _one_string(comment: str, py_ret: str, cpp_ret: str, java_ret: str):
    """Programs that read one string s and print solve(s)."""
    return {
        "python": f"""
            import sys

            <<HELPERS>>

            # {comment}
            def solve(s: str) -> {py_ret}:
                <<BODY>>


            def main() -> None:
                s = sys.stdin.read().split()[0]
                print(solve(s))


            main()
        """,
        "cpp": f"""
            #include <bits/stdc++.h>
            using namespace std;

            <<HELPERS>>

            // {comment}
            {cpp_ret} solve(const string& s) {{
                <<BODY>>
            }}

            int main() {{
                ios::sync_with_stdio(false);
                cin.tie(nullptr);
                string s;
                cin >> s;
                cout << solve(s) << '\\n';
            }}
        """,
        "java": f"""
            import java.io.*;
            import java.util.*;

            public class Main {{
                <<JIO>>

                <<HELPERS>>

                // {comment}
                static {java_ret} solve(String s) {{
                    <<BODY>>
                }}

                public static void main(String[] args) throws IOException {{
                    openInput();
                    String s = next();
                    System.out.println(solve(s));
                }}
            }}
        """,
    }


# Prefix function, shared by several solutions.
_PI = {
    "python": """
        def prefix_function(s: str) -> list[int]:
            # pi[i] = length of the longest proper prefix of s[0..i] that is also a suffix of it.
            pi = [0] * len(s)
            k = 0
            for i in range(1, len(s)):
                while k and s[i] != s[k]:
                    k = pi[k - 1]
                if s[i] == s[k]:
                    k += 1
                pi[i] = k
            return pi
    """,
    "cpp": """
        // pi[i] = length of the longest proper prefix of s[0..i] that is also a suffix of it.
        vector<int> prefixFunction(const string& s) {
            vector<int> pi(s.size(), 0);
            for (int i = 1, k = 0; i < (int)s.size(); i++) {
                while (k && s[i] != s[k]) k = pi[k - 1];
                if (s[i] == s[k]) k++;
                pi[i] = k;
            }
            return pi;
        }
    """,
    "java": """
        // pi[i] = length of the longest proper prefix of s[0..i] that is also a suffix of it.
        static int[] prefixFunction(String s) {
            int[] pi = new int[s.length()];
            for (int i = 1, k = 0; i < s.length(); i++) {
                while (k > 0 && s.charAt(i) != s.charAt(k)) k = pi[k - 1];
                if (s.charAt(i) == s.charAt(k)) k++;
                pi[i] = k;
            }
            return pi;
        }
    """,
}

# Double polynomial hash (two primes), shared by the hashing solutions.
_HASH = {
    "python": """
        M1, M2 = 1_000_000_007, 998_244_353
        B1, B2 = 131, 137


        def prefix_hashes(s: str, base: int, mod: int) -> tuple[list[int], list[int]]:
            # h[i] = hash of s[:i]; p[i] = base ** i, both modulo mod.
            h, p = [0] * (len(s) + 1), [1] * (len(s) + 1)
            for i, ch in enumerate(s):
                h[i + 1] = (h[i] * base + ord(ch)) % mod
                p[i + 1] = p[i] * base % mod
            return h, p


        def window_keys(h1, p1, h2, p2, length: int) -> list[int]:
            # One 64-bit key per window of the given length (both hashes packed together).
            a, b = p1[length], p2[length]
            k1 = [(x - y * a) % M1 for x, y in zip(h1[length:], h1)]
            k2 = [(x - y * b) % M2 for x, y in zip(h2[length:], h2)]
            return [x * M2 + y for x, y in zip(k1, k2)]
    """,
    "cpp": """
        const long long M1 = 1000000007LL, M2 = 998244353LL, B1 = 131, B2 = 137;

        // h[i] = hash of s[0..i); p[i] = base^i, both modulo mod.
        void prefixHashes(const string& s, long long base, long long mod, vector<long long>& h, vector<long long>& p) {
            int n = s.size();
            h.assign(n + 1, 0);
            p.assign(n + 1, 1);
            for (int i = 0; i < n; i++) {
                h[i + 1] = (h[i] * base + (unsigned char)s[i]) % mod;
                p[i + 1] = p[i] * base % mod;
            }
        }

        // One 64-bit key per window of the given length (both hashes packed together).
        vector<long long> windowKeys(const vector<long long>& h1, const vector<long long>& p1,
                                     const vector<long long>& h2, const vector<long long>& p2, int len) {
            int n = h1.size() - 1;
            vector<long long> keys;
            keys.reserve(n - len + 1);
            for (int i = 0; i + len <= n; i++) {
                long long x = ((h1[i + len] - h1[i] * p1[len]) % M1 + M1) % M1;
                long long y = ((h2[i + len] - h2[i] * p2[len]) % M2 + M2) % M2;
                keys.push_back(x * M2 + y);
            }
            return keys;
        }
    """,
    "java": """
        static final long M1 = 1_000_000_007L, M2 = 998_244_353L, B1 = 131, B2 = 137;

        // Returns {h, p}: h[i] = hash of s[0..i), p[i] = base^i, both modulo mod.
        static long[][] prefixHashes(String s, long base, long mod) {
            int n = s.length();
            long[] h = new long[n + 1], p = new long[n + 1];
            p[0] = 1;
            for (int i = 0; i < n; i++) {
                h[i + 1] = (h[i] * base + s.charAt(i)) % mod;
                p[i + 1] = p[i] * base % mod;
            }
            return new long[][] {h, p};
        }

        // One 64-bit key per window of the given length (both hashes packed together).
        static long[] windowKeys(long[] h1, long[] p1, long[] h2, long[] p2, int len) {
            int n = h1.length - 1;
            long[] keys = new long[n - len + 1];
            for (int i = 0; i + len <= n; i++) {
                long x = ((h1[i + len] - h1[i] * p1[len]) % M1 + M1) % M1;
                long y = ((h2[i + len] - h2[i] * p2[len]) % M2 + M2) % M2;
                keys[i] = x * M2 + y;
            }
            return keys;
        }
    """,
}

# ---------------------------------------------------------------------------------------------
# 1. All occurrences of a pattern (KMP)
# ---------------------------------------------------------------------------------------------

_KMP_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the 0-based start positions of every (possibly overlapping) occurrence of pat in text, increasing.
        def solve(text: str, pat: str) -> list[int]:
            <<BODY>>


        def main() -> None:
            text, pat = sys.stdin.read().split()[:2]
            spots = solve(text, pat)
            print(len(spots))
            print(" ".join(map(str, spots)))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the 0-based start positions of every (possibly overlapping) occurrence of pat in text, increasing.
        vector<int> solve(const string& text, const string& pat) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string text, pat;
            cin >> text >> pat;
            auto spots = solve(text, pat);
            string out = to_string(spots.size()) + "\\n";
            for (int i = 0; i < (int)spots.size(); i++) out += (i ? " " : "") + to_string(spots[i]);
            cout << out << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the 0-based start positions of every (possibly overlapping) occurrence of pat in text, increasing.
            static List<Integer> solve(String text, String pat) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                String text = next(), pat = next();
                List<Integer> spots = solve(text, pat);
                StringBuilder sb = new StringBuilder();
                sb.append(spots.size()).append('\\n');
                for (int i = 0; i < spots.size(); i++) sb.append(i > 0 ? " " : "").append(spots.get(i));
                System.out.println(sb);
            }
        }
    """,
}

_KMP_S, _KMP_X = _progs(
    _KMP_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers=_PI,
    body={
        "python": """
            # Run the prefix function on pat + '#' + text: a value equal to len(pat) marks a match ending there.
            m = len(pat)
            pi = prefix_function(pat + "#" + text)
            return [i - 2 * m for i in range(len(pi)) if pi[i] == m]
        """,
        "cpp": """
            // Run the prefix function on pat + '#' + text: a value equal to |pat| marks a match ending there.
            int m = pat.size();
            vector<int> pi = prefixFunction(pat + "#" + text);
            vector<int> spots;
            for (int i = 0; i < (int)pi.size(); i++)
                if (pi[i] == m) spots.push_back(i - 2 * m);
            return spots;
        """,
        "java": """
            // Run the prefix function on pat + '#' + text: a value equal to |pat| marks a match ending there.
            int m = pat.length();
            int[] pi = prefixFunction(pat + "#" + text);
            List<Integer> spots = new ArrayList<>();
            for (int i = 0; i < pi.length; i++)
                if (pi[i] == m) spots.add(i - 2 * m);
            return spots;
        """,
    },
)


def _kmp_big():
    rnd = random.Random(1501)
    n = 150_000
    t1 = "a" * n
    p1 = "a" * 2000 + "b"  # never matches; naive scanning does ~2000 steps at every position
    t2 = "".join(rnd.choice("ab") for _ in range(n))
    p2 = "".join(rnd.choice("ab") for _ in range(12))
    return [f"{t1}\n{p1}", f"{t2}\n{p2}"]


# ---------------------------------------------------------------------------------------------
# 2. Z-function total
# ---------------------------------------------------------------------------------------------

_Z_S, _Z_X = _progs(
    _one_string(
        "Return the sum over i = 1..n-1 of the length of the longest common prefix of s and s[i:].",
        "int", "long long", "long",
    ),
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    body={
        "python": """
            n = len(s)
            z = [0] * n
            left = right = 0  # [left, right) is the rightmost window known to match a prefix of s
            for i in range(1, n):
                if i < right:
                    z[i] = min(right - i, z[i - left])  # reuse what we know inside the window
                while i + z[i] < n and s[z[i]] == s[i + z[i]]:
                    z[i] += 1
                if i + z[i] > right:
                    left, right = i, i + z[i]
            return sum(z)
        """,
        "cpp": """
            int n = s.size();
            vector<int> z(n, 0);
            long long total = 0;
            for (int i = 1, left = 0, right = 0; i < n; i++) {  // [left, right) matches a prefix of s
                if (i < right) z[i] = min(right - i, z[i - left]);
                while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
                if (i + z[i] > right) {
                    left = i;
                    right = i + z[i];
                }
                total += z[i];
            }
            return total;
        """,
        "java": """
            int n = s.length();
            int[] z = new int[n];
            long total = 0;
            for (int i = 1, left = 0, right = 0; i < n; i++) {  // [left, right) matches a prefix of s
                if (i < right) z[i] = Math.min(right - i, z[i - left]);
                while (i + z[i] < n && s.charAt(z[i]) == s.charAt(i + z[i])) z[i]++;
                if (i + z[i] > right) {
                    left = i;
                    right = i + z[i];
                }
                total += z[i];
            }
            return total;
        """,
    },
)


def _z_big():
    rnd = random.Random(1502)
    n = 200_000
    s1 = "a" * n
    s2 = ("abaab" * (n // 5))[: n - 1] + "c"
    return [s1, s2, "".join(rnd.choice("ab") for _ in range(n))]


# ---------------------------------------------------------------------------------------------
# 3. Distinct pieces of length k (rolling hash)
# ---------------------------------------------------------------------------------------------

_DISTINCT_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return how many different substrings of length k the string s has.
        def solve(s: str, k: int) -> int:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            k, s = int(data[0]), data[1]
            print(solve(s, k))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return how many different substrings of length k the string s has.
        long long solve(const string& s, int k) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int k;
            string s;
            cin >> k >> s;
            cout << solve(s, k) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return how many different substrings of length k the string s has.
            static long solve(String s, int k) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int k = nextInt();
                String s = next();
                System.out.println(solve(s, k));
            }
        }
    """,
}

_DISTINCT_S, _DISTINCT_X = _progs(
    _DISTINCT_T,
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    helpers=_HASH,
    body={
        "python": """
            h1, p1 = prefix_hashes(s, B1, M1)
            h2, p2 = prefix_hashes(s, B2, M2)
            return len(set(window_keys(h1, p1, h2, p2, k)))
        """,
        "cpp": """
            vector<long long> h1, p1, h2, p2;
            prefixHashes(s, B1, M1, h1, p1);
            prefixHashes(s, B2, M2, h2, p2);
            vector<long long> keys = windowKeys(h1, p1, h2, p2, k);
            sort(keys.begin(), keys.end());
            return unique(keys.begin(), keys.end()) - keys.begin();
        """,
        "java": """
            long[][] a = prefixHashes(s, B1, M1), b = prefixHashes(s, B2, M2);
            long[] keys = windowKeys(a[0], a[1], b[0], b[1], k);
            Arrays.sort(keys);
            long distinct = 0;
            for (int i = 0; i < keys.length; i++)
                if (i == 0 || keys[i] != keys[i - 1]) distinct++;
            return distinct;
        """,
    },
)


def _distinct_big():
    rnd = random.Random(1503)
    n = 200_000
    s1 = "".join(rnd.choice("abc") for _ in range(n))
    s2 = ("xyz" * n)[:n]
    s3 = "".join(rnd.choice("ab") for _ in range(n))
    return [f"12\n{s1}", f"50000\n{s2}", f"17\n{s3}"]


# ---------------------------------------------------------------------------------------------
# 4. Trie: count words with a prefix
# ---------------------------------------------------------------------------------------------

_TRIE_T = {
    "python": """
        import sys

        <<HELPERS>>


        class PrefixCounter:
            def __init__(self) -> None:
                <<INIT>>

            # Store one more copy of word.
            def add(self, word: str) -> None:
                <<ADD>>

            # Return how many stored words (counting repeats) start with prefix.
            def count(self, prefix: str) -> int:
                <<COUNT>>


        def main() -> None:
            data = sys.stdin.read().split()
            q = int(data[0])
            pc = PrefixCounter()
            out = []
            for k in range(q):
                op, w = data[1 + 2 * k], data[2 + 2 * k]
                if op == "add":
                    pc.add(w)
                else:
                    out.append(str(pc.count(w)))
            print("\\n".join(out))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        struct PrefixCounter {
            <<FIELDS>>

            // Store one more copy of word.
            void add(const string& word) {
                <<ADD>>
            }

            // Return how many stored words (counting repeats) start with prefix.
            int count(const string& prefix) {
                <<COUNT>>
            }
        };

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int q;
            cin >> q;
            PrefixCounter pc;
            string out;
            while (q--) {
                string op, w;
                cin >> op >> w;
                if (op == "add") pc.add(w);
                else out += to_string(pc.count(w)) + "\\n";
            }
            cout << out;
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            static class PrefixCounter {
                <<FIELDS>>

                // Store one more copy of word.
                void add(String word) {
                    <<ADD>>
                }

                // Return how many stored words (counting repeats) start with prefix.
                int count(String prefix) {
                    <<COUNT>>
                }
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int q = nextInt();
                PrefixCounter pc = new PrefixCounter();
                StringBuilder sb = new StringBuilder();
                while (q-- > 0) {
                    String op = next(), w = next();
                    if (op.equals("add")) pc.add(w);
                    else sb.append(pc.count(w)).append('\\n');
                }
                System.out.print(sb);
            }
        }
    """,
}


def _trie_progs():
    starter, solution = {}, {}
    default = {
        "python": {"INIT": "pass", "ADD": "pass", "COUNT": "return 0"},
        "cpp": {"FIELDS": "", "ADD": "", "COUNT": "return 0;"},
        "java": {"FIELDS": "", "ADD": "", "COUNT": "return 0;"},
    }
    done = {
        "python": {
            "INIT": """
                self.children: list[dict[str, int]] = [{}]  # node 0 is the root
                self.passing: list[int] = [0]  # how many stored words pass through each node
            """,
            "ADD": """
                node = 0
                for ch in word:
                    nxt = self.children[node].get(ch)
                    if nxt is None:
                        nxt = len(self.children)
                        self.children[node][ch] = nxt
                        self.children.append({})
                        self.passing.append(0)
                    node = nxt
                    self.passing[node] += 1
            """,
            "COUNT": """
                node = 0
                for ch in prefix:
                    node = self.children[node].get(ch, -1)
                    if node < 0:
                        return 0  # no stored word continues this way
                return self.passing[node]
            """,
        },
        "cpp": {
            "FIELDS": """
                vector<array<int, 26>> next{array<int, 26>{}};  // child index per letter, 0 = none (node 0 is the root)
                vector<int> passing{0};  // how many stored words pass through each node
            """,
            "ADD": """
                int node = 0;
                for (char ch : word) {
                    int c = ch - 'a';
                    if (!next[node][c]) {
                        next[node][c] = next.size();
                        next.push_back(array<int, 26>{});
                        passing.push_back(0);
                    }
                    node = next[node][c];
                    passing[node]++;
                }
            """,
            "COUNT": """
                int node = 0;
                for (char ch : prefix) {
                    node = next[node][ch - 'a'];
                    if (!node) return 0;  // no stored word continues this way
                }
                return passing[node];
            """,
        },
        "java": {
            "FIELDS": """
                int[][] next = new int[1 << 10][];  // child index per letter, 0 = none (node 0 is the root)
                int[] passing = new int[1 << 10];  // how many stored words pass through each node
                int size = 1;

                PrefixCounter() {
                    next[0] = new int[26];
                }
            """,
            "ADD": """
                int node = 0;
                for (int i = 0; i < word.length(); i++) {
                    int c = word.charAt(i) - 'a';
                    if (next[node][c] == 0) {
                        if (size == next.length) {
                            next = Arrays.copyOf(next, size * 2);
                            passing = Arrays.copyOf(passing, size * 2);
                        }
                        next[size] = new int[26];
                        next[node][c] = size++;
                    }
                    node = next[node][c];
                    passing[node]++;
                }
            """,
            "COUNT": """
                int node = 0;
                for (int i = 0; i < prefix.length(); i++) {
                    node = next[node][prefix.charAt(i) - 'a'];
                    if (node == 0) return 0;  // no stored word continues this way
                }
                return passing[node];
            """,
        },
    }
    for lang in ("python", "cpp", "java"):
        common = {"JIO": _JIO, "HELPERS": ""}
        starter[lang] = _fill(_TRIE_T[lang], {**common, **default[lang]}, lang)
        solution[lang] = _fill(_TRIE_T[lang], {**common, **done[lang]}, lang)
    return starter, solution


_TRIE_S, _TRIE_X = _trie_progs()


def _trie_big():
    rnd = random.Random(1504)
    ops = []
    stems = ["".join(rnd.choice("abcde") for _ in range(rnd.randint(1, 6))) for _ in range(300)]
    budget = 250_000
    while budget > 0:
        w = rnd.choice(stems) + "".join(rnd.choice("abcde") for _ in range(rnd.randint(0, 8)))
        if rnd.random() < 0.5:
            ops.append(f"add {w}")
        else:
            ops.append(f"count {w[: rnd.randint(1, len(w))]}")
        budget -= len(ops[-1]) + 1
    return [f"{len(ops)}\n" + "\n".join(ops)]


# ---------------------------------------------------------------------------------------------
# 5. Longest common prefix
# ---------------------------------------------------------------------------------------------

_LCP_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the longest prefix shared by every word (possibly empty).
        def solve(words: list[str]) -> str:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            ans = solve(data[1 : 1 + n])
            print(ans if ans else "NONE")


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the longest prefix shared by every word (possibly empty).
        string solve(const vector<string>& words) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<string> words(n);
            for (auto& w : words) cin >> w;
            string ans = solve(words);
            cout << (ans.empty() ? "NONE" : ans) << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the longest prefix shared by every word (possibly empty).
            static String solve(String[] words) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                String[] words = new String[n];
                for (int i = 0; i < n; i++) words[i] = next();
                String ans = solve(words);
                System.out.println(ans.isEmpty() ? "NONE" : ans);
            }
        }
    """,
}

_LCP_S, _LCP_X = _progs(
    _LCP_T,
    default={"python": 'return ""', "cpp": 'return "";', "java": 'return "";'},
    body={
        "python": """
            # Only the alphabetically first and last words matter: every other word sits between them.
            lo, hi = min(words), max(words)
            k = 0
            while k < len(lo) and lo[k] == hi[k]:
                k += 1
            return lo[:k]
        """,
        "cpp": """
            // Only the alphabetically first and last words matter: every other word sits between them.
            auto [lo, hi] = minmax_element(words.begin(), words.end());
            size_t k = 0;
            while (k < lo->size() && (*lo)[k] == (*hi)[k]) k++;
            return lo->substr(0, k);
        """,
        "java": """
            // Only the alphabetically first and last words matter: every other word sits between them.
            String lo = words[0], hi = words[0];
            for (String w : words) {
                if (w.compareTo(lo) < 0) lo = w;
                if (w.compareTo(hi) > 0) hi = w;
            }
            int k = 0;
            while (k < lo.length() && lo.charAt(k) == hi.charAt(k)) k++;
            return lo.substring(0, k);
        """,
    },
)


def _lcp_big():
    rnd = random.Random(1505)
    base = "".join(rnd.choice("pq") for _ in range(900))
    words = [base + "".join(rnd.choice("pqr") for _ in range(rnd.randint(0, 5))) for _ in range(300)]
    words[rnd.randrange(300)] = base[:777]
    return [f"{len(words)}\n" + "\n".join(words)]


# ---------------------------------------------------------------------------------------------
# 6. Replace words by their shortest root
# ---------------------------------------------------------------------------------------------

_ROOT_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return the words, each replaced by the shortest root that is a prefix of it (unchanged if none is).
        def solve(roots: list[str], words: list[str]) -> list[str]:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            roots = data[1 : 1 + n]
            m = int(data[1 + n])
            words = data[2 + n : 2 + n + m]
            print(" ".join(solve(roots, words)))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the words, each replaced by the shortest root that is a prefix of it (unchanged if none is).
        vector<string> solve(const vector<string>& roots, const vector<string>& words) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, m;
            cin >> n;
            vector<string> roots(n);
            for (auto& r : roots) cin >> r;
            cin >> m;
            vector<string> words(m);
            for (auto& w : words) cin >> w;
            auto res = solve(roots, words);
            string out;
            for (int i = 0; i < (int)res.size(); i++) out += (i ? " " : "") + res[i];
            cout << out << '\\n';
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the words, each replaced by the shortest root that is a prefix of it (unchanged if none is).
            static String[] solve(String[] roots, String[] words) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                String[] roots = new String[n];
                for (int i = 0; i < n; i++) roots[i] = next();
                int m = nextInt();
                String[] words = new String[m];
                for (int i = 0; i < m; i++) words[i] = next();
                System.out.println(String.join(" ", solve(roots, words)));
            }
        }
    """,
}

_ROOT_S, _ROOT_X = _progs(
    _ROOT_T,
    default={"python": "return words", "cpp": "return words;", "java": "return words;"},
    body={
        "python": """
            # Trie of the roots; `end` marks nodes where a root finishes.
            children: list[dict[str, int]] = [{}]
            end = [False]
            for r in roots:
                node = 0
                for ch in r:
                    if ch not in children[node]:
                        children[node][ch] = len(children)
                        children.append({})
                        end.append(False)
                    node = children[node][ch]
                end[node] = True
            out = []
            for w in words:
                node, cut = 0, 0
                for i, ch in enumerate(w):
                    node = children[node].get(ch, -1)
                    if node < 0:
                        break
                    if end[node]:
                        cut = i + 1  # first root met on the way down is the shortest
                        break
                out.append(w[:cut] if cut else w)
            return out
        """,
        "cpp": """
            // Trie of the roots; `isEnd` marks nodes where a root finishes. Child 0 means "none".
            vector<array<int, 26>> nxt(1);
            vector<bool> isEnd(1, false);
            for (auto& r : roots) {
                int node = 0;
                for (char ch : r) {
                    int c = ch - 'a';
                    if (!nxt[node][c]) {
                        nxt[node][c] = nxt.size();
                        nxt.push_back({});
                        isEnd.push_back(false);
                    }
                    node = nxt[node][c];
                }
                isEnd[node] = true;
            }
            vector<string> out;
            for (auto& w : words) {
                int node = 0, cut = 0;
                for (int i = 0; i < (int)w.size(); i++) {
                    node = nxt[node][w[i] - 'a'];
                    if (!node) break;
                    if (isEnd[node]) {  // first root met on the way down is the shortest
                        cut = i + 1;
                        break;
                    }
                }
                out.push_back(cut ? w.substr(0, cut) : w);
            }
            return out;
        """,
        "java": """
            // Trie of the roots; `isEnd` marks nodes where a root finishes. Child 0 means "none".
            int total = 1;
            for (String r : roots) total += r.length();
            int[][] nxt = new int[total][26];
            boolean[] isEnd = new boolean[total];
            int size = 1;
            for (String r : roots) {
                int node = 0;
                for (int i = 0; i < r.length(); i++) {
                    int c = r.charAt(i) - 'a';
                    if (nxt[node][c] == 0) nxt[node][c] = size++;
                    node = nxt[node][c];
                }
                isEnd[node] = true;
            }
            String[] out = new String[words.length];
            for (int k = 0; k < words.length; k++) {
                String w = words[k];
                int node = 0, cut = 0;
                for (int i = 0; i < w.length(); i++) {
                    node = nxt[node][w.charAt(i) - 'a'];
                    if (node == 0) break;
                    if (isEnd[node]) {  // first root met on the way down is the shortest
                        cut = i + 1;
                        break;
                    }
                }
                out[k] = cut > 0 ? w.substring(0, cut) : w;
            }
            return out;
        """,
    },
)


def _root_big():
    rnd = random.Random(1506)
    roots = sorted({"".join(rnd.choice("abcd") for _ in range(rnd.randint(3, 9))) for _ in range(3000)})
    words = ["".join(rnd.choice("abcd") for _ in range(rnd.randint(1, 12))) for _ in range(20000)]
    return [f"{len(roots)}\n{' '.join(roots)}\n{len(words)}\n{' '.join(words)}"]


# ---------------------------------------------------------------------------------------------
# 7. Repeated 10-letter codes
# ---------------------------------------------------------------------------------------------

_DNA_T = {
    "python": """
        import sys

        <<HELPERS>>

        # Return every 10-letter substring that occurs at least twice, in sorted order, each listed once.
        def solve(s: str) -> list[str]:
            <<BODY>>


        def main() -> None:
            s = sys.stdin.read().split()[0]
            res = solve(s)
            print("\\n".join([str(len(res))] + res))


        main()
    """,
    "cpp": """
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every 10-letter substring that occurs at least twice, in sorted order, each listed once.
        vector<string> solve(const string& s) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string s;
            cin >> s;
            auto res = solve(s);
            string out = to_string(res.size()) + "\\n";
            for (auto& r : res) out += r + "\\n";
            cout << out;
        }
    """,
    "java": """
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every 10-letter substring that occurs at least twice, in sorted order, each listed once.
            static List<String> solve(String s) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                String s = next();
                List<String> res = solve(s);
                StringBuilder sb = new StringBuilder();
                sb.append(res.size()).append('\\n');
                for (String r : res) sb.append(r).append('\\n');
                System.out.print(sb);
            }
        }
    """,
}

_DNA_S, _DNA_X = _progs(
    _DNA_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    body={
        "python": """
            # Each letter is 2 bits, so a 10-letter window is a 20-bit number we can slide in O(1).
            code = {"A": 0, "C": 1, "G": 2, "T": 3}
            mask = (1 << 20) - 1
            seen = bytearray(1 << 20)  # 0 = unseen, 1 = seen once, 2 = repeated
            repeated: list[int] = []
            window = 0
            for i, ch in enumerate(s):
                window = ((window << 2) | code[ch]) & mask
                if i >= 9:
                    if seen[window] == 1:
                        repeated.append(window)
                    if seen[window] < 2:
                        seen[window] += 1
            letters = "ACGT"
            # Sorting the codes sorts the strings, because A < C < G < T matches 0 < 1 < 2 < 3.
            return ["".join(letters[(w >> (2 * (9 - j))) & 3] for j in range(10)) for w in sorted(repeated)]
        """,
        "cpp": """
            // Each letter is 2 bits, so a 10-letter window is a 20-bit number we can slide in O(1).
            auto code = [](char c) { return c == 'A' ? 0 : c == 'C' ? 1 : c == 'G' ? 2 : 3; };
            const int mask = (1 << 20) - 1;
            vector<unsigned char> seen(1 << 20, 0);  // 0 = unseen, 1 = seen once, 2 = repeated
            vector<int> repeated;
            int window = 0;
            for (int i = 0; i < (int)s.size(); i++) {
                window = ((window << 2) | code(s[i])) & mask;
                if (i >= 9) {
                    if (seen[window] == 1) repeated.push_back(window);
                    if (seen[window] < 2) seen[window]++;
                }
            }
            sort(repeated.begin(), repeated.end());  // A < C < G < T matches 0 < 1 < 2 < 3
            vector<string> out;
            for (int w : repeated) {
                string t(10, 'A');
                for (int j = 9; j >= 0; j--, w >>= 2) t[j] = "ACGT"[w & 3];
                out.push_back(t);
            }
            return out;
        """,
        "java": """
            // Each letter is 2 bits, so a 10-letter window is a 20-bit number we can slide in O(1).
            final int mask = (1 << 20) - 1;
            byte[] seen = new byte[1 << 20];  // 0 = unseen, 1 = seen once, 2 = repeated
            List<Integer> repeated = new ArrayList<>();
            int window = 0;
            for (int i = 0; i < s.length(); i++) {
                window = ((window << 2) | "ACGT".indexOf(s.charAt(i))) & mask;
                if (i >= 9) {
                    if (seen[window] == 1) repeated.add(window);
                    if (seen[window] < 2) seen[window]++;
                }
            }
            Collections.sort(repeated);  // A < C < G < T matches 0 < 1 < 2 < 3
            List<String> out = new ArrayList<>();
            for (int w : repeated) {
                char[] t = new char[10];
                for (int j = 9; j >= 0; j--, w >>= 2) t[j] = "ACGT".charAt(w & 3);
                out.add(new String(t));
            }
            return out;
        """,
    },
)


def _dna_big():
    rnd = random.Random(1507)
    s1 = "".join(rnd.choice("ACGT") for _ in range(100_000))
    s2 = ("ACGTTGCA" * 25_000)[:200_000]
    return [s1, s2]


# ---------------------------------------------------------------------------------------------
# 8. Fewest letters in front to make a palindrome (KMP trick)
# ---------------------------------------------------------------------------------------------

_FRONT_S, _FRONT_X = _progs(
    _one_string(
        "Return the fewest letters that must be written in front of s to turn it into a palindrome.",
        "int", "int", "int",
    ),
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    helpers=_PI,
    body={
        "python": """
            # The longest palindromic prefix of s is the longest prefix of s that is also a suffix of reversed(s).
            # The prefix function of s + '#' + reversed(s) gives exactly that at its last position.
            pi = prefix_function(s + "#" + s[::-1])
            return len(s) - pi[-1]
        """,
        "cpp": """
            // The longest palindromic prefix of s is the longest prefix of s that is also a suffix of reversed(s).
            string r(s.rbegin(), s.rend());
            vector<int> pi = prefixFunction(s + "#" + r);
            return (int)s.size() - pi.back();
        """,
        "java": """
            // The longest palindromic prefix of s is the longest prefix of s that is also a suffix of reversed(s).
            String r = new StringBuilder(s).reverse().toString();
            int[] pi = prefixFunction(s + "#" + r);
            return s.length() - pi[pi.length - 1];
        """,
    },
)


def _front_big():
    rnd = random.Random(1508)
    n = 200_000
    s1 = "a" * (n // 2) + "b" + "a" * (n // 2 - 1)
    half = "".join(rnd.choice("ab") for _ in range(60_000))
    s2 = half + half[::-1] + "".join(rnd.choice("ab") for _ in range(50_000))
    s3 = "a" * (n - 1) + "b"
    return [s1, s2, s3]


# ---------------------------------------------------------------------------------------------
# 9. Smallest repeating block
# ---------------------------------------------------------------------------------------------

_BLOCK_S, _BLOCK_X = _progs(
    _one_string(
        "Return the length of the shortest block that, repeated a whole number of times, spells s.",
        "int", "int", "int",
    ),
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    helpers=_PI,
    body={
        "python": """
            n = len(s)
            p = n - prefix_function(s)[-1]  # shortest period of s
            return p if n % p == 0 else n  # the period only tiles s exactly if it divides n
        """,
        "cpp": """
            int n = s.size();
            int p = n - prefixFunction(s).back();  // shortest period of s
            return n % p == 0 ? p : n;  // the period only tiles s exactly if it divides n
        """,
        "java": """
            int n = s.length();
            int[] pi = prefixFunction(s);
            int p = n - pi[n - 1];  // shortest period of s
            return n % p == 0 ? p : n;  // the period only tiles s exactly if it divides n
        """,
    },
)


def _block_big():
    unit = "abcabdabcabe"
    return [unit * (200_000 // len(unit)), unit * (199_992 // len(unit)) + "abcabdab", "z" * 199_999]


# ---------------------------------------------------------------------------------------------
# 10. Longest substring seen twice (binary search + hashing)
# ---------------------------------------------------------------------------------------------

_TWICE_S, _TWICE_X = _progs(
    _one_string(
        "Return the length of the longest substring that occurs at least twice in s (occurrences may overlap).",
        "int", "int", "int",
    ),
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    helpers=_HASH,
    body={
        "python": """
            h1, p1 = prefix_hashes(s, B1, M1)
            h2, p2 = prefix_hashes(s, B2, M2)

            def repeats(length: int) -> bool:
                keys = window_keys(h1, p1, h2, p2, length)
                return len(set(keys)) < len(keys)

            # If some length-L substring repeats, so does a length-(L-1) one: the answer is a threshold.
            lo, hi = 0, len(s) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if repeats(mid):
                    lo = mid
                else:
                    hi = mid - 1
            return lo
        """,
        "cpp": """
            vector<long long> h1, p1, h2, p2;
            prefixHashes(s, B1, M1, h1, p1);
            prefixHashes(s, B2, M2, h2, p2);
            auto repeats = [&](int len) {
                vector<long long> keys = windowKeys(h1, p1, h2, p2, len);
                sort(keys.begin(), keys.end());
                return adjacent_find(keys.begin(), keys.end()) != keys.end();
            };
            // If some length-L substring repeats, so does a length-(L-1) one: the answer is a threshold.
            int lo = 0, hi = (int)s.size() - 1;
            while (lo < hi) {
                int mid = (lo + hi + 1) / 2;
                if (repeats(mid)) lo = mid;
                else hi = mid - 1;
            }
            return lo;
        """,
        "java": """
            long[][] a = prefixHashes(s, B1, M1), b = prefixHashes(s, B2, M2);
            // If some length-L substring repeats, so does a length-(L-1) one: the answer is a threshold.
            int lo = 0, hi = s.length() - 1;
            while (lo < hi) {
                int mid = (lo + hi + 1) / 2;
                long[] keys = windowKeys(a[0], a[1], b[0], b[1], mid);
                Arrays.sort(keys);
                boolean rep = false;
                for (int i = 1; i < keys.length && !rep; i++) rep = keys[i] == keys[i - 1];
                if (rep) lo = mid;
                else hi = mid - 1;
            }
            return lo;
        """,
    },
)


def _twice_big():
    rnd = random.Random(1510)
    n = 100_000
    s1 = "".join(rnd.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    block = "".join(rnd.choice("ab") for _ in range(20_000))
    s2 = "".join(rnd.choice("cd") for _ in range(30_000)) + block + "".join(rnd.choice("ef") for _ in range(30_000)) + block
    s3 = "q" * n
    return [s1, s2, s3]


PROBLEMS = [
    problem(
        id="kmp-pattern-spots-in-text",
        title="Every spot where a pattern appears",
        difficulty="medium",
        track="dsa",
        patterns=["strings", "kmp"],
        related=["algo-str-matching", "cp-str-prefix-z"],
        statement="""
            A plagiarism checker scans a long text for a short phrase. Both are strings of lowercase letters, with
            no spaces.

            Print every position where the pattern starts in the text (0-based). Occurrences **may overlap**: in
            `aaaa` the pattern `aa` starts at `0`, `1` and `2`.
        """,
        input_format="The first line has the text. The second line has the pattern.",
        output_format="""
            The first line has the number of occurrences. The second line has their start positions in increasing
            order, separated by spaces (it is empty when there are none).
        """,
        constraints=["1 ≤ |pattern|, |text| ≤ 2·10^5", "lowercase English letters only"],
        hints=[
            "Checking the pattern at every position costs `|text| · |pattern|` in the worst case, for example `aaaa…a` with `aaa…ab`. Can a failed comparison tell you where to try next?",
            "The prefix function `pi[i]` is the length of the longest proper prefix of `s[0..i]` that is also a suffix of it. On a mismatch, fall back to `pi[k-1]` instead of restarting from zero.",
            "Compute the prefix function of `pattern + '#' + text`. Every index where it equals `|pattern|` is where a match ends.",
        ],
        approach="""
            Build the **prefix function** of `t = pattern + '#' + text`. For each `i`, `pi[i]` is the longest
            proper prefix of `t[0..i]` that is also a suffix ending at `i`. The `#` never appears in either string, so
            no value can exceed `m = |pattern|`, and `pi[i] == m` means that the `m` characters ending at `i` equal
            the pattern. Such an `i` is inside the text part, and the match starts at `i - 2m` in the text.

            Computing `pi` takes **linear time**: a pointer `k` holds the current matched length; on a mismatch
            it jumps back to `pi[k-1]` (the next shorter prefix that is also a suffix) instead of starting over.
            `k` rises by at most one per character and every jump lowers it, so the total work is
            `O(n + m)`.

            Overlapping matches come for free, since after a full match `k` keeps the longest border of the
            pattern. Naive checking is `O(n · m)`, about `3·10^8` steps on the hidden tests. A common slip is
            writing the separator as a letter that can appear in the strings.
        """,
        complexity="O(|text| + |pattern|) time and space",
        starter=_KMP_S,
        solution=_KMP_X,
        tests=[
            "cabcabcab\ncabcab",
            "chaichai\nlassi",
            "a\na",
            "a\nab",
            "aaaaa\naa",
            "abababab\naba",
            "mississippi\nissi",
            "xyzxyzxyz\nxyzxyzxyz",
            "banana\nna",
            "abcde\ne",
        ],
        big=_kmp_big,
    ),
    problem(
        id="z-function-prefix-echo-total",
        title="Total prefix echo of a string",
        difficulty="medium",
        track="dsa",
        patterns=["strings", "z-function"],
        related=["algo-str-matching", "cp-str-prefix-z"],
        statement="""
            A sound engineer stores a tune as a string of lowercase letters. For every position `i ≥ 1`, the *echo*
            at `i` is the length of the longest stretch starting at `i` that exactly repeats the start of the tune,
            that is, the longest common prefix of `s` and `s[i:]`.

            Print the **sum of the echoes** over all positions `i` from `1` to `n - 1`. For example, for `abab` the
            echoes are `0, 2, 0`, so the total is `2`.
        """,
        input_format="A single string `s` of lowercase letters.",
        output_format="Print one integer: the total echo (it can exceed 2^31).",
        constraints=["1 ≤ |s| ≤ 2·10^5"],
        hints=[
            "Comparing from scratch at every position is `O(n²)` for strings like `aaaa…`. Can earlier comparisons help?",
            "Keep the window `[l, r)` that matched a prefix of `s` and reaches furthest right. For `i` inside it, `s[i..r)` equals `s[i-l..r-l)`, whose echo you already know.",
            "Start `z[i]` at `min(r - i, z[i - l])`, then extend by direct comparison, and move the window if you passed `r`. That's the Z-function.",
        ],
        approach="""
            The echo at `i` is the classic **Z-function** value `z[i]`. Compute it in linear time by keeping the
            window `[l, r)`: the match with a prefix of `s` that reaches furthest right so far.

            For a new `i`:

            - if `i < r`, the text `s[i..r)` is a copy of `s[i-l..r-l)`, so `z[i]` is at least
              `min(r - i, z[i - l])`;
            - then extend `z[i]` by comparing characters directly;
            - if `i + z[i] > r`, make `[i, i + z[i])` the new window.

            Every successful direct comparison pushes `r` to the right, and `r` never moves left, so the total
            number of comparisons is `O(n)`. Summing all `z[i]` gives the answer.

            For `s = aaaa…a` the total is `n(n-1)/2`, about `2·10^10` for the largest input, so use a 64-bit sum
            in C++ and Java. The naive method (compare from scratch at each `i`) takes `O(n²)` on exactly that kind
            of input.
        """,
        complexity="O(n) time and space",
        starter=_Z_S,
        solution=_Z_X,
        tests=["abab", "aaaa", "x", "abc", "aabxaab", "abacaba", "zzzzzzzzzz", "abaabaabaab", "qwertyqwerty", "aabaabaaab"],
        big=_z_big,
    ),
    problem(
        id="rolling-hash-distinct-k-pieces",
        title="Different pieces of a fixed length",
        difficulty="medium",
        track="dsa",
        patterns=["strings", "hashing", "sliding-window"],
        related=["algo-str-matching", "cp-str-hashing"],
        statement="""
            A data team wants to know how varied a long log string is. Given a string `s` of lowercase letters and a
            length `k`, count how many **different** substrings of length exactly `k` appear in `s`. Overlapping
            pieces count, but a piece that appears several times is counted once.
        """,
        input_format="The first line has `k`. The second line has the string `s`.",
        output_format="Print the number of distinct substrings of length `k`.",
        constraints=["1 ≤ k ≤ |s| ≤ 2·10^5", "lowercase English letters only"],
        hints=[
            "Putting every length-`k` slice into a set is correct, but each slice costs `O(k)` to build and hash: `O(n · k)` total.",
            "A polynomial hash of a window can be updated in O(1) when the window slides. Even better, with prefix hashes `h` and powers `p`, the hash of `s[i..i+k)` is `h[i+k] - h[i]·p[k]` (mod a prime).",
            "Collisions are rare but possible with one modulus. Use two different primes and pack the two hashes into one 64-bit key, then count distinct keys.",
        ],
        approach="""
            Treat a string as a number in base `B` modulo a large prime `M`: `hash(t) = Σ t[j]·B^(len-1-j) mod M`.
            Precompute prefix hashes `h[i] = hash(s[0..i))` and powers `p[i] = B^i`. Then any window hash is

            `hash(s[i..i+k)) = (h[i+k] − h[i]·p[k]) mod M`,

            an O(1) formula. So all `n − k + 1` window hashes cost `O(n)` in total, and the answer is the number of
            distinct values.

            Two different substrings can share a hash (a *collision*). With one prime near `10^9` and `2·10^5`
            windows, a collision somewhere is quite likely (birthday paradox). Using **two** independent moduli and
            packing them into one 64-bit key makes the chance negligible (about `n² / 10^18`).

            Counting distinct keys with a hash set or by sorting is `O(n)` or `O(n log n)`. The traps: negative
            values after subtraction in C++ and Java (add `M` before the final `%`), and 64-bit overflow if the
            modulus is larger than about `3·10^9`.
        """,
        complexity="O(n log n) time with sorting (O(n) expected with a hash set), O(n) space",
        starter=_DISTINCT_S,
        solution=_DISTINCT_X,
        tests=[
            "2\nabcabc",
            "3\naaaaaa",
            "1\nz",
            "1\nabcdefghijklmnopqrstuvwxyz",
            "5\nabcde",
            "2\nababababab",
            "3\nmississippi",
            "4\nchaichaichai",
            "6\nabcdefabcdeg",
        ],
        big=_distinct_big,
    ),
    problem(
        id="trie-prefix-count-stream",
        title="Counting stored words by prefix",
        difficulty="medium",
        track="dsa",
        patterns=["trie", "strings", "design"],
        related=["algo-ads-trie"],
        statement="""
            A search box remembers the words people type. It receives `q` operations, one per line:

            - `add w`: store one more copy of the word `w` (the same word can be stored many times);
            - `count p`: print how many stored words, counting repeats, **start with** `p` (a word counts as
              starting with itself).

            Implement the `PrefixCounter` class so that both operations are fast.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has an operation: `add w` or `count p`.",
        output_format="For every `count` operation, print the answer on its own line.",
        constraints=["1 ≤ q ≤ 5·10^4", "words are lowercase, 1 ≤ length ≤ 20", "total length of all words is at most 2.5·10^5"],
        hints=[
            "Scanning every stored word for each query is far too slow. Words that share a prefix share a path from the root of a tree.",
            "In a trie, each node is a prefix. When you add a word, walk (and create) its path letter by letter.",
            "Store at each node how many added words pass through it. Then `count p` is just: walk `p`'s path and read that number (0 if the path breaks).",
        ],
        approach="""
            Use a **trie**: a tree whose edges are letters, so every node stands for the prefix spelled on the path
            from the root. Give each node a counter `passing`: the number of stored words whose path goes through
            that node.

            - `add w`: start at the root and follow `w` letter by letter, creating missing children; increment
              `passing` at every node on the path (not the root).
            - `count p`: follow `p` from the root. If a letter is missing, no stored word has this prefix: answer
              `0`. Otherwise the answer is `passing` at the final node, because exactly those words go through it.

            Each operation costs `O(length)`, independent of how many words are stored, so the total is
            `O(total length)`. Memory is one node per distinct prefix; with arrays of 26 children that is
            `26 × nodes` integers, or use a hash map per node to save space.

            Traps: counting only *exact* words (a separate end-of-word counter), which gives the wrong answer for
            prefixes; and incrementing at the root, which would make `count` of a prefix off by the root count.
        """,
        complexity="O(length) per operation; O(total length) nodes",
        starter=_TRIE_S,
        solution=_TRIE_X,
        tests=[
            "7\nadd cricket\nadd crisp\nadd cream\ncount cri\ncount cr\ncount crisp\ncount bat",
            "5\nadd tea\nadd tea\ncount tea\nadd team\ncount tea",
            "1\ncount a",
            "3\nadd a\ncount a\ncount aa",
            "6\nadd abc\ncount abcd\ncount abc\ncount ab\ncount a\ncount b",
            "8\nadd mumbai\nadd mysore\nadd madurai\ncount m\ncount mu\nadd mumbai\ncount mumbai\ncount my",
            "6\ncount x\nadd xyz\ncount x\nadd xy\ncount xy\ncount xyz",
        ],
        big=_trie_big,
    ),
    problem(
        id="shared-start-of-all-words",
        title="The start every word shares",
        difficulty="easy",
        track="dsa",
        patterns=["strings", "sorting"],
        related=["algo-str-basics"],
        statement="""
            A librarian lists `n` book codes made of lowercase letters and wants the longest piece that **every**
            code begins with, so she can print it once on the shelf label.

            Print the longest common prefix of all the codes. If they share no first letter at all, print `NONE`.
        """,
        input_format="The first line has `n`. The next `n` lines each have one code.",
        output_format="Print the longest common prefix, or `NONE` if it is empty.",
        constraints=["1 ≤ n ≤ 10^4", "1 ≤ code length ≤ 1000", "total length of all codes is at most 2·10^5"],
        hints=[
            "The answer can't be longer than the shortest code. Compare the codes column by column.",
            "Alternatively, shrink a candidate prefix: start with the first code and cut it down while some code doesn't start with it.",
            "Neat shortcut: in alphabetical order, the first and the last code differ the most. The common prefix of just those two is the answer for all.",
        ],
        approach="""
            Any method that compares character by character until the first disagreement works. A tidy one:
            take the alphabetically **smallest** code `lo` and **largest** code `hi`, and return their common
            prefix.

            Why is that enough? Suppose `lo` and `hi` share the first `k` letters. Every other code `w` lies between
            them alphabetically, so it must also begin with those `k` letters (if it differed earlier, it would be
            smaller than `lo` or larger than `hi`). And no longer prefix can be shared by everyone, since `lo` and
            `hi` themselves disagree at position `k` (or one of them ends there).

            Finding the min and max costs `O(total length)` comparisons in the worst case, and the final scan is
            `O(length)`. The column-by-column method has the same bound. The edge cases to watch are a single code
            (the whole code is the answer), a code that is a prefix of the others, and an empty answer, which must
            print `NONE`.
        """,
        complexity="O(total length) time, O(1) extra space",
        starter=_LCP_S,
        solution=_LCP_X,
        tests=[
            "3\nphysicist\nphysiology\nphysical",
            "3\nmaths\nhistory\nart",
            "1\nsolo",
            "2\nab\nab",
            "3\nchemistry\nchem\nchemical",
            "4\nzebra\nzeal\nzero\nzest",
            "2\na\nb",
            "5\nqqqq\nqqq\nqqqqq\nqq\nqqqqqq",
            "3\nabc\nabd\nab",
        ],
        big=_lcp_big,
    ),
    problem(
        id="trie-shortest-root-replace",
        title="Shorten every word to its root",
        difficulty="medium",
        track="dsa",
        patterns=["trie", "strings"],
        related=["algo-ads-trie"],
        statement="""
            A language app keeps a list of **roots** (like `cook` or `play`). To group related words, it rewrites a
            sentence so that every word that **starts with** some root is replaced by that root. If several roots
            fit a word, it uses the **shortest** one. Words with no matching root stay as they are.

            For example, with roots `run play pla` the sentence `running players plan runway` becomes
            `run pla pla run`.
        """,
        input_format="""
            The first line has `n`, then a line with `n` roots. Then a line with `m`, then a line with the `m` words of
            the sentence. Everything is lowercase.
        """,
        output_format="Print the rewritten sentence, words separated by single spaces.",
        constraints=["1 ≤ n, m ≤ 2·10^4", "1 ≤ root length, word length ≤ 100", "total length of roots and words ≤ 2.5·10^5"],
        hints=[
            "Checking every root against every word is `n · m` comparisons: too many.",
            "Put all roots in a trie and mark the nodes where a root ends.",
            "For each word, walk down the trie letter by letter. The **first** marked node you meet is the shortest root; if the path breaks first, keep the word.",
        ],
        approach="""
            Insert every root into a **trie** and mark the node where each root ends. A root that is a prefix of a
            word corresponds to a marked node on the word's path from the root of the trie.

            For each word, walk down the trie one letter at a time:

            - if the next letter has no child, no root is a prefix of the word: keep it unchanged;
            - if you reach a marked node after `i + 1` letters, that's the shortest root fitting the word (any
              shorter root would have been marked earlier on this same path): output `word[:i+1]`.

            Building the trie is `O(total root length)`, and each word costs at most `O(min(word length, longest
            root))`, so the whole job is linear in the input size. Sorting roots by length and testing each with
            `startswith` would be correct but `O(n · m)` in the worst case.

            Two details: stop at the **first** marked node (not the last one) and remember that a word equal to a
            root is replaced by itself, which changes nothing.
        """,
        complexity="O(total length of roots + total length of words)",
        starter=_ROOT_S,
        solution=_ROOT_X,
        tests=[
            "3\nrun play pla\n4\nrunning players plan runway",
            "2\ncook bake\n5\ncooking is baking a cake",
            "1\na\n1\nb",
            "1\nabc\n3\nab abc abcd",
            "3\nz zz zzz\n3\nzzzz zz z",
            "4\nhome house ho hous\n4\nhomework household hotel hustle",
            "2\nxylo phone\n3\nxylophone phonebook phone",
            "3\nb ba bat\n5\nbatman banana bob cat b",
        ],
        big=_root_big,
    ),
    problem(
        id="gene-code-ten-letter-repeats",
        title="Ten-letter codes that repeat",
        difficulty="medium",
        track="dsa",
        patterns=["strings", "hashing", "sliding-window", "bitmask"],
        related=["algo-hash-patterns", "algo-str-matching"],
        statement="""
            A biology lab writes a gene sample as a string over the letters `A`, `C`, `G` and `T`. Researchers look
            for **10-letter stretches that appear more than once** in the sample (occurrences may overlap).

            Print every 10-letter substring that occurs at least twice, each listed once, in alphabetical order.
        """,
        input_format="A single string over `A`, `C`, `G`, `T`.",
        output_format="""
            The first line has the number of such substrings (possibly `0`). Then print them one per line in
            alphabetical order.
        """,
        constraints=["1 ≤ |s| ≤ 2·10^5"],
        hints=[
            "Slide a window of length 10 and count every window in a hash map. That's already `O(10 · n)`.",
            "Only four letters: each fits in 2 bits, so a 10-letter window is a 20-bit number.",
            "Slide the number: shift left by 2, add the new letter's code, and keep the low 20 bits. Track windows seen once and seen twice in an array of size `2^20`.",
        ],
        approach="""
            Map `A, C, G, T` to `0, 1, 2, 3`. A 10-letter window is then a number with 20 bits, and moving the window
            one step is `w = ((w << 2) | code) & (2^20 − 1)`: shift out the oldest letter, shift in the newest.
            This is a *perfect* rolling hash: different windows always get different numbers, so no collisions
            are possible.

            Keep a byte array `seen` of size `2^20` (about a million entries): `0` = not seen, `1` = seen once,
            `2` = already reported. When a window is seen for the second time, record it. Each window is handled in
            O(1), so the scan is **O(n)**.

            For the output, sort the recorded numbers. Because the codes keep the alphabetical order of the letters
            (`A < C < G < T`) and every string has the same length, sorting the numbers sorts the strings. Then decode
            each number back to letters, two bits at a time from the high end. A hash map of substrings also works
            but costs `O(10 · n)` time and much more memory. Remember strings shorter than 10 give `0`.
        """,
        complexity="O(n + r log r) time for r repeated codes, O(4^10) space",
        starter=_DNA_S,
        solution=_DNA_X,
        tests=[
            "ACGTACGTACGTACGT",
            "TTTTTTTTTTTTTT",
            "ACGT",
            "AAAAAAAAAA",
            "AAAAAAAAAAA",
            "ACGTTGCAACGTTGCAACGTTGCA",
            "TTTGGCCCAATTTGGCCCAAGGGTTTGGCCCAA",
            "GATTACAGATTACAGATTACA",
            "CCCCCCCCCCAGGGGGGGGGGACCCCCCCCCC",
        ],
        big=_dna_big,
    ),
    problem(
        id="front-padding-for-palindrome",
        title="Fewest letters in front to make a palindrome",
        difficulty="hard",
        track="dsa",
        patterns=["strings", "kmp"],
        related=["algo-str-matching", "cp-str-prefix-z"],
        statement="""
            A sign painter has already painted a word on a long board, but the shop owner wants the sign to read the
            same from both ends. The painter may only add letters **in front of** the word.

            Print the **fewest** letters that must be added at the front so that the whole sign becomes a palindrome.
            For example, `noonday` needs three letters (`yad` in front gives `yadnoonday`), and `level` needs none.
        """,
        input_format="A single string of lowercase letters.",
        output_format="Print one integer: the fewest letters to add at the front.",
        constraints=["1 ≤ |s| ≤ 2·10^5"],
        hints=[
            "Whatever you add at the front must mirror the end of `s`. So the part of `s` you *don't* need to mirror is a palindrome at the start of `s`. Which one?",
            "The answer is `|s| − (length of the longest palindromic prefix of s)`. Testing each prefix directly is `O(n²)`.",
            "A prefix of `s` is a palindrome exactly when it equals a suffix of `reverse(s)`. The prefix function of `s + '#' + reverse(s)` gives the longest such match at its last position.",
        ],
        approach="""
            Adding letters only at the front means the final palindrome ends with `s`. If `s = P + Q` where `P` is a
            palindrome, we can write `reverse(Q)` in front and get `reverse(Q) + P + Q`, which reads the same both
            ways. Conversely, the letters we keep unmatched must form a palindromic prefix. So the answer is
            `n − L`, where `L` is the length of the **longest palindromic prefix** of `s`.

            To find `L` in linear time, use the KMP trick. A prefix `P` of `s` is a palindrome iff `P` equals the
            last `|P|` letters of `reverse(s)`. Build `t = s + '#' + reverse(s)` and its prefix function. The value at
            the last position is the longest prefix of `t` (that is, of `s`; the `#` stops it from crossing over) that
            is also a suffix of `t` (that is, of `reverse(s)`). That's exactly `L`.

            Total **O(n)** time and space. Checking every prefix for being a palindrome is `O(n²)`, too slow on
            strings like `aaa…abaaa…a`. Forgetting the separator can make the match run past the middle and return
            a value larger than `n`.
        """,
        complexity="O(n) time and space",
        starter=_FRONT_S,
        solution=_FRONT_X,
        tests=["noonday", "pqrs", "a", "aa", "ab", "racecar", "racecars", "abab", "aabba", "baaaa", "kayakyak", "level"],
        big=_front_big,
    ),
    problem(
        id="smallest-repeating-block-length",
        title="The shortest block that builds a string",
        difficulty="easy",
        track="dsa",
        patterns=["strings", "kmp"],
        related=["algo-str-matching"],
        statement="""
            A tile designer describes a border pattern as a string of lowercase letters. She wants to know the
            **shortest block** that, laid down some whole number of times one after another, produces exactly the
            border. For example, `abcabcabc` is `abc` three times, so the answer is `3`; `abcab` can't be built from
            a shorter block, so the answer is `5`.
        """,
        input_format="A single string `s` of lowercase letters.",
        output_format="Print the length of the shortest block.",
        constraints=["1 ≤ |s| ≤ 2·10^5"],
        hints=[
            "A block length must divide `n`. You could try every divisor and check, which is fast enough, but there's a one-liner with the prefix function.",
            "If the longest proper prefix of `s` that is also a suffix has length `b`, then `p = n − b` is the smallest *period* of `s` (`s[i] = s[i+p]` for all valid `i`).",
            "The smallest period tiles `s` exactly only when it divides `n`. If it doesn't, no shorter block works and the answer is `n`.",
        ],
        approach="""
            Compute the prefix function and let `b = pi[n−1]`, the length of the longest proper **border** (a prefix
            that is also a suffix). Then `p = n − b` is the smallest period of `s`: shifting `s` by `p` lines it up with
            itself, because the border overlaps itself exactly that way.

            If `p` divides `n`, the block `s[0..p)` repeated `n / p` times gives `s`, and no shorter block can work
            (a shorter block would be a shorter period). If `p` doesn't divide `n`, then **no** block shorter than `n`
            tiles `s`. A tiling block of length `d < n` is a period with `d ≤ n/2`, and `p ≤ d`, so `p + d ≤ n`. The
            periodicity lemma (Fine and Wilf) then makes `gcd(p, d)` a period too; since `p` is the smallest,
            `p` divides `d`, which divides `n`, a contradiction. So the answer is `n`.

            Prefix function: **O(n)** time and space. The divisor-checking approach is `O(n · d(n))`, also fine
            here, but the period trick is the one to remember. The classic slip: returning `n − pi[n−1]` without
            checking divisibility (for `abcab` that gives `3`, but `abc` repeated doesn't give `abcab`).
        """,
        complexity="O(n) time and space",
        starter=_BLOCK_S,
        solution=_BLOCK_X,
        tests=["abcabcabc", "abcab", "a", "zzzz", "abab", "ababa", "abcdabcdabcd", "aabaab", "aabaabaa", "xyxyxyxyz"],
        big=_block_big,
    ),
    problem(
        id="longest-twice-seen-substring",
        title="Longest stretch that appears twice",
        difficulty="hard",
        track="dsa",
        patterns=["strings", "hashing", "binary-search"],
        related=["cp-str-hashing", "algo-bs-answer"],
        statement="""
            A copy-detection tool reads a long string of lowercase letters and looks for the **longest substring that
            occurs at least twice**. The two occurrences must start at different positions but **may overlap**:
            in `aaaa`, the substring `aaa` occurs at positions `0` and `1`.

            Print the length of that longest repeated substring, or `0` if no letter repeats at all.
        """,
        input_format="A single string `s` of lowercase letters.",
        output_format="Print one integer: the length of the longest repeated substring.",
        constraints=["1 ≤ |s| ≤ 10^5"],
        hints=[
            "If some substring of length `L` appears twice, then its first `L − 1` letters also appear twice. So the answers form a yes…yes, no…no pattern in `L`.",
            "Binary search on `L`. You only need a fast test: does any length-`L` substring appear twice?",
            "For the test, compute all window hashes of length `L` in O(n) with prefix hashes, and check for a duplicate with a set or by sorting. Use two moduli to make collisions negligible.",
        ],
        approach="""
            **Monotonic property:** if a length-`L` substring occurs at positions `i ≠ j`, its length-`(L−1)` prefix
            occurs at the same two positions. So `repeats(L)` is true for all `L` up to the answer and false
            beyond, and we can **binary search** for the largest true `L` in `[0, n−1]`.

            **The test `repeats(L)`:** with prefix hashes `h` and powers `p`, the hash of `s[i..i+L)` is
            `(h[i+L] − h[i]·p[L]) mod M`, computed in O(1). Collect all `n − L + 1` window hashes and check whether
            any value occurs twice (hash set, or sort and compare neighbours). To keep false matches negligible,
            use two primes and pack both hashes into one 64-bit key.

            That's `O(log n)` tests of `O(n)` (or `O(n log n)` with sorting) each: **O(n log² n)** at worst. A
            suffix array with an LCP array solves it in `O(n log n)` exactly, but is much longer to write. Checking
            every pair of positions is `O(n²)` or worse. Watch the search bounds: the answer can be `0`
            (all letters different) and at most `n − 1` (a string of one repeated letter).
        """,
        complexity="O(n log² n) time with sorting, O(n) space",
        starter=_TWICE_S,
        solution=_TWICE_X,
        tests=["papaya", "wxyz", "a", "aaaa", "abcabc", "abcbabc", "mississippi", "abcdefghijklmnopqrstuvwxyza", "zzyzzyzz", "pqrspqrtpqrs"],
        big=_twice_big,
    ),
]

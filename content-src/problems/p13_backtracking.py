"""Backtracking: subsets, orders, combinations, constraint search. All statements, stories and tests are original."""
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


def _progs(tmpl: dict[str, str], default: dict[str, str], helpers: dict[str, str], body: dict[str, str]):
    """Returns (starter, solution) dicts for python/cpp/java."""
    starter, solution = {}, {}
    for lang in ("python", "cpp", "java"):
        common = {"JIO": _JIO}
        starter[lang] = _fill(tmpl[lang], {**common, "HELPERS": "", "BODY": default[lang]}, lang)
        solution[lang] = _fill(tmpl[lang], {**common, "HELPERS": helpers.get(lang, ""), "BODY": body[lang]}, lang)
    return starter, solution


# ---------------------------------------------------------------------------------------------
# 1. All subsets
# ---------------------------------------------------------------------------------------------

_SUBSETS_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return every subset, each sorted ascending, listed in lexicographic order (a prefix comes first).
        def solve(nums: list[int]) -> list[list[int]]:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            nums = [int(x) for x in data[1 : 1 + n]]
            subsets = solve(nums)
            out = [str(len(subsets))]
            for s in subsets:
                out.append(" ".join(map(str, [len(s)] + s)))
            print("\n".join(out))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every subset, each sorted ascending, listed in lexicographic order (a prefix comes first).
        vector<vector<int>> solve(vector<int> nums) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<int> nums(n);
            for (auto& x : nums) cin >> x;
            auto subsets = solve(nums);
            string out = to_string(subsets.size()) + "\n";
            for (auto& s : subsets) {
                out += to_string(s.size());
                for (int x : s) out += " " + to_string(x);
                out += "\n";
            }
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every subset, each sorted ascending, listed in lexicographic order (a prefix comes first).
            static List<List<Integer>> solve(int[] nums) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                int[] nums = new int[n];
                for (int i = 0; i < n; i++) nums[i] = nextInt();
                List<List<Integer>> subsets = solve(nums);
                StringBuilder sb = new StringBuilder();
                sb.append(subsets.size()).append('\n');
                for (List<Integer> s : subsets) {
                    sb.append(s.size());
                    for (int x : s) sb.append(' ').append(x);
                    sb.append('\n');
                }
                System.out.print(sb);
            }
        }
    """,
}

_SUBSETS_S, _SUBSETS_X = _progs(
    _SUBSETS_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void subsetsFrom(const vector<int>& a, int start, vector<int>& cur, vector<vector<int>>& res) {
                res.push_back(cur);
                for (int i = start; i < (int)a.size(); i++) {
                    cur.push_back(a[i]);
                    subsetsFrom(a, i + 1, cur, res);
                    cur.pop_back();
                }
            }
        """,
        "java": r"""
            static void subsetsFrom(int[] a, int start, ArrayList<Integer> cur, List<List<Integer>> res) {
                res.add(new ArrayList<>(cur));
                for (int i = start; i < a.length; i++) {
                    cur.add(a[i]);
                    subsetsFrom(a, i + 1, cur, res);
                    cur.remove(cur.size() - 1);
                }
            }
        """,
    },
    body={
        "python": r"""
            nums = sorted(nums)
            res: list[list[int]] = []
            cur: list[int] = []

            def go(start: int) -> None:
                res.append(cur[:])
                for i in range(start, len(nums)):
                    cur.append(nums[i])
                    go(i + 1)
                    cur.pop()

            go(0)
            return res
        """,
        "cpp": r"""
            sort(nums.begin(), nums.end());
            vector<vector<int>> res;
            vector<int> cur;
            subsetsFrom(nums, 0, cur, res);
            return res;
        """,
        "java": r"""
            int[] a = nums.clone();
            Arrays.sort(a);
            List<List<Integer>> res = new ArrayList<>();
            subsetsFrom(a, 0, new ArrayList<>(), res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 2. Permutations
# ---------------------------------------------------------------------------------------------

_PERM_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return every ordering of nums, listed in lexicographic order.
        def solve(nums: list[int]) -> list[list[int]]:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n = int(data[0])
            nums = [int(x) for x in data[1 : 1 + n]]
            orders = solve(nums)
            out = [str(len(orders))]
            for p in orders:
                out.append(" ".join(map(str, p)))
            print("\n".join(out))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every ordering of nums, listed in lexicographic order.
        vector<vector<int>> solve(vector<int> nums) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            vector<int> nums(n);
            for (auto& x : nums) cin >> x;
            auto orders = solve(nums);
            string out = to_string(orders.size()) + "\n";
            for (auto& p : orders) {
                for (int i = 0; i < (int)p.size(); i++) out += (i ? " " : "") + to_string(p[i]);
                out += "\n";
            }
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every ordering of nums, listed in lexicographic order.
            static List<int[]> solve(int[] nums) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                int[] nums = new int[n];
                for (int i = 0; i < n; i++) nums[i] = nextInt();
                List<int[]> orders = solve(nums);
                StringBuilder sb = new StringBuilder();
                sb.append(orders.size()).append('\n');
                for (int[] p : orders) {
                    for (int i = 0; i < p.length; i++) sb.append(i > 0 ? " " : "").append(p[i]);
                    sb.append('\n');
                }
                System.out.print(sb);
            }
        }
    """,
}

_PERM_S, _PERM_X = _progs(
    _PERM_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void orderFrom(const vector<int>& a, vector<bool>& used, vector<int>& cur, vector<vector<int>>& res) {
                if (cur.size() == a.size()) {
                    res.push_back(cur);
                    return;
                }
                for (int i = 0; i < (int)a.size(); i++) {
                    if (used[i]) continue;
                    used[i] = true;
                    cur.push_back(a[i]);
                    orderFrom(a, used, cur, res);
                    cur.pop_back();
                    used[i] = false;
                }
            }
        """,
        "java": r"""
            static void orderFrom(int[] a, boolean[] used, int[] cur, int depth, List<int[]> res) {
                if (depth == a.length) {
                    res.add(cur.clone());
                    return;
                }
                for (int i = 0; i < a.length; i++) {
                    if (used[i]) continue;
                    used[i] = true;
                    cur[depth] = a[i];
                    orderFrom(a, used, cur, depth + 1, res);
                    used[i] = false;
                }
            }
        """,
    },
    body={
        "python": r"""
            nums = sorted(nums)
            n = len(nums)
            used = [False] * n
            cur: list[int] = []
            res: list[list[int]] = []

            def go() -> None:
                if len(cur) == n:
                    res.append(cur[:])
                    return
                for i in range(n):
                    if not used[i]:
                        used[i] = True
                        cur.append(nums[i])
                        go()
                        cur.pop()
                        used[i] = False

            go()
            return res
        """,
        "cpp": r"""
            sort(nums.begin(), nums.end());
            vector<vector<int>> res;
            vector<int> cur;
            vector<bool> used(nums.size(), false);
            orderFrom(nums, used, cur, res);
            return res;
        """,
        "java": r"""
            int[] a = nums.clone();
            Arrays.sort(a);
            List<int[]> res = new ArrayList<>();
            orderFrom(a, new boolean[a.length], new int[a.length], 0, res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 3. Combination sum (unlimited reuse)
# ---------------------------------------------------------------------------------------------

_COMBO_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return every multiset of coins (values may repeat) adding up to target.
        # Each list non-decreasing; the lists in lexicographic order.
        def solve(coins: list[int], target: int) -> list[list[int]]:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            n, target = int(data[0]), int(data[1])
            coins = [int(x) for x in data[2 : 2 + n]]
            ways = solve(coins, target)
            out = [str(len(ways))]
            for w in ways:
                out.append(" ".join(map(str, [len(w)] + w)))
            print("\n".join(out))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every multiset of coins (values may repeat) adding up to target.
        // Each list non-decreasing; the lists in lexicographic order.
        vector<vector<int>> solve(vector<int> coins, int target) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n, target;
            cin >> n >> target;
            vector<int> coins(n);
            for (auto& x : coins) cin >> x;
            auto ways = solve(coins, target);
            string out = to_string(ways.size()) + "\n";
            for (auto& w : ways) {
                out += to_string(w.size());
                for (int x : w) out += " " + to_string(x);
                out += "\n";
            }
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every multiset of coins (values may repeat) adding up to target.
            // Each list non-decreasing; the lists in lexicographic order.
            static List<List<Integer>> solve(int[] coins, int target) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                int target = nextInt();
                int[] coins = new int[n];
                for (int i = 0; i < n; i++) coins[i] = nextInt();
                List<List<Integer>> ways = solve(coins, target);
                StringBuilder sb = new StringBuilder();
                sb.append(ways.size()).append('\n');
                for (List<Integer> w : ways) {
                    sb.append(w.size());
                    for (int x : w) sb.append(' ').append(x);
                    sb.append('\n');
                }
                System.out.print(sb);
            }
        }
    """,
}

_COMBO_S, _COMBO_X = _progs(
    _COMBO_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void payFrom(const vector<int>& c, int start, int left, vector<int>& cur, vector<vector<int>>& res) {
                if (left == 0) {
                    res.push_back(cur);
                    return;
                }
                for (int i = start; i < (int)c.size() && c[i] <= left; i++) {
                    cur.push_back(c[i]);
                    payFrom(c, i, left - c[i], cur, res);
                    cur.pop_back();
                }
            }
        """,
        "java": r"""
            static void payFrom(int[] c, int start, int left, ArrayList<Integer> cur, List<List<Integer>> res) {
                if (left == 0) {
                    res.add(new ArrayList<>(cur));
                    return;
                }
                for (int i = start; i < c.length && c[i] <= left; i++) {
                    cur.add(c[i]);
                    payFrom(c, i, left - c[i], cur, res);
                    cur.remove(cur.size() - 1);
                }
            }
        """,
    },
    body={
        "python": r"""
            coins = sorted(coins)
            res: list[list[int]] = []
            cur: list[int] = []

            def go(start: int, left: int) -> None:
                if left == 0:
                    res.append(cur[:])
                    return
                for i in range(start, len(coins)):
                    if coins[i] > left:
                        break  # sorted, so every later coin is too big as well
                    cur.append(coins[i])
                    go(i, left - coins[i])  # i, not i + 1: the same coin may be used again
                    cur.pop()

            go(0, target)
            return res
        """,
        "cpp": r"""
            sort(coins.begin(), coins.end());
            vector<vector<int>> res;
            vector<int> cur;
            payFrom(coins, 0, target, cur, res);
            return res;
        """,
        "java": r"""
            int[] c = coins.clone();
            Arrays.sort(c);
            List<List<Integer>> res = new ArrayList<>();
            payFrom(c, 0, target, new ArrayList<>(), res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 4. Balanced bracket strings
# ---------------------------------------------------------------------------------------------

_PAREN_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return every balanced string of n '(' and n ')', in lexicographic order ('(' before ')').
        def solve(n: int) -> list[str]:
            <<BODY>>


        def main() -> None:
            n = int(sys.stdin.read().split()[0])
            res = solve(n)
            print("\n".join([str(len(res))] + res))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every balanced string of n '(' and n ')', in lexicographic order ('(' before ')').
        vector<string> solve(int n) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int n;
            cin >> n;
            auto res = solve(n);
            string out = to_string(res.size()) + "\n";
            for (auto& s : res) out += s + "\n";
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every balanced string of n '(' and n ')', in lexicographic order ('(' before ')').
            static List<String> solve(int n) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int n = nextInt();
                List<String> res = solve(n);
                StringBuilder sb = new StringBuilder();
                sb.append(res.size()).append('\n');
                for (String s : res) sb.append(s).append('\n');
                System.out.print(sb);
            }
        }
    """,
}

_PAREN_S, _PAREN_X = _progs(
    _PAREN_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void build(int n, int open, int close, string& cur, vector<string>& res) {
                if ((int)cur.size() == 2 * n) {
                    res.push_back(cur);
                    return;
                }
                if (open < n) {
                    cur.push_back('(');
                    build(n, open + 1, close, cur, res);
                    cur.pop_back();
                }
                if (close < open) {
                    cur.push_back(')');
                    build(n, open, close + 1, cur, res);
                    cur.pop_back();
                }
            }
        """,
        "java": r"""
            static void build(int n, int open, int close, char[] cur, List<String> res) {
                int len = open + close;
                if (len == 2 * n) {
                    res.add(new String(cur));
                    return;
                }
                if (open < n) {
                    cur[len] = '(';
                    build(n, open + 1, close, cur, res);
                }
                if (close < open) {
                    cur[len] = ')';
                    build(n, open, close + 1, cur, res);
                }
            }
        """,
    },
    body={
        "python": r"""
            res: list[str] = []
            cur: list[str] = []

            def go(opened: int, closed: int) -> None:
                if len(cur) == 2 * n:
                    res.append("".join(cur))
                    return
                if opened < n:
                    cur.append("(")
                    go(opened + 1, closed)
                    cur.pop()
                if closed < opened:
                    cur.append(")")
                    go(opened, closed + 1)
                    cur.pop()

            go(0, 0)
            return res
        """,
        "cpp": r"""
            vector<string> res;
            string cur;
            build(n, 0, 0, cur, res);
            return res;
        """,
        "java": r"""
            List<String> res = new ArrayList<>();
            build(n, 0, 0, new char[2 * n], res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 5. Keypad letter spellings
# ---------------------------------------------------------------------------------------------

_KEYPAD_T = {
    "python": r"""
        import sys

        KEYS = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

        <<HELPERS>>

        # Return every word the digits can spell (one letter per digit), in lexicographic order.
        def solve(digits: str) -> list[str]:
            <<BODY>>


        def main() -> None:
            digits = sys.stdin.read().split()[0]
            res = solve(digits)
            print("\n".join([str(len(res))] + res))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        const string KEYS[10] = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

        <<HELPERS>>

        // Return every word the digits can spell (one letter per digit), in lexicographic order.
        vector<string> solve(const string& digits) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string digits;
            cin >> digits;
            auto res = solve(digits);
            string out = to_string(res.size()) + "\n";
            for (auto& s : res) out += s + "\n";
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            static final String[] KEYS = {"", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"};

            <<JIO>>

            <<HELPERS>>

            // Return every word the digits can spell (one letter per digit), in lexicographic order.
            static List<String> solve(String digits) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                String digits = next();
                List<String> res = solve(digits);
                StringBuilder sb = new StringBuilder();
                sb.append(res.size()).append('\n');
                for (String s : res) sb.append(s).append('\n');
                System.out.print(sb);
            }
        }
    """,
}

_KEYPAD_S, _KEYPAD_X = _progs(
    _KEYPAD_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void spell(const string& d, int i, string& cur, vector<string>& res) {
                if (i == (int)d.size()) {
                    res.push_back(cur);
                    return;
                }
                for (char ch : KEYS[d[i] - '0']) {
                    cur.push_back(ch);
                    spell(d, i + 1, cur, res);
                    cur.pop_back();
                }
            }
        """,
        "java": r"""
            static void spell(String d, int i, char[] cur, List<String> res) {
                if (i == d.length()) {
                    res.add(new String(cur));
                    return;
                }
                for (char ch : KEYS[d.charAt(i) - '0'].toCharArray()) {
                    cur[i] = ch;
                    spell(d, i + 1, cur, res);
                }
            }
        """,
    },
    body={
        "python": r"""
            res: list[str] = []
            cur: list[str] = []

            def go(i: int) -> None:
                if i == len(digits):
                    res.append("".join(cur))
                    return
                for ch in KEYS[digits[i]]:
                    cur.append(ch)
                    go(i + 1)
                    cur.pop()

            go(0)
            return res
        """,
        "cpp": r"""
            vector<string> res;
            string cur;
            spell(digits, 0, cur, res);
            return res;
        """,
        "java": r"""
            List<String> res = new ArrayList<>();
            spell(digits, 0, new char[digits.length()], res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 6. N queens count
# ---------------------------------------------------------------------------------------------

_QUEENS_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return the number of ways to place n queens on an n x n board so that no two attack each other.
        def solve(n: int) -> int:
            <<BODY>>


        def main() -> None:
            n = int(sys.stdin.read().split()[0])
            print(solve(n))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return the number of ways to place n queens on an n x n board so that no two attack each other.
        long long solve(int n) {
            <<BODY>>
        }

        int main() {
            int n;
            cin >> n;
            cout << solve(n) << '\n';
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return the number of ways to place n queens on an n x n board so that no two attack each other.
            static long solve(int n) {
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

_QUEENS_S, _QUEENS_X = _progs(
    _QUEENS_T,
    default={"python": "return 0", "cpp": "return 0;", "java": "return 0;"},
    helpers={
        "cpp": r"""
            // cols, d1, d2: bitmasks of columns and diagonals already attacked in the current row.
            long long place(int full, int cols, int d1, int d2) {
                if (cols == full) return 1;
                long long ways = 0;
                int free = full & ~(cols | d1 | d2);
                while (free) {
                    int bit = free & -free;
                    free -= bit;
                    ways += place(full, cols | bit, ((d1 | bit) << 1) & full, (d2 | bit) >> 1);
                }
                return ways;
            }
        """,
        "java": r"""
            // cols, d1, d2: bitmasks of columns and diagonals already attacked in the current row.
            static long place(int full, int cols, int d1, int d2) {
                if (cols == full) return 1;
                long ways = 0;
                int free = full & ~(cols | d1 | d2);
                while (free != 0) {
                    int bit = free & -free;
                    free -= bit;
                    ways += place(full, cols | bit, ((d1 | bit) << 1) & full, (d2 | bit) >> 1);
                }
                return ways;
            }
        """,
    },
    body={
        "python": r"""
            full = (1 << n) - 1

            # cols, d1, d2: bitmasks of columns and diagonals already attacked in the current row.
            def place(cols: int, d1: int, d2: int) -> int:
                if cols == full:
                    return 1
                ways = 0
                free = full & ~(cols | d1 | d2)
                while free:
                    bit = free & -free
                    free -= bit
                    ways += place(cols | bit, ((d1 | bit) << 1) & full, (d2 | bit) >> 1)
                return ways

            return place(0, 0, 0)
        """,
        "cpp": r"""
            return place((1 << n) - 1, 0, 0, 0);
        """,
        "java": r"""
            return place((1 << n) - 1, 0, 0, 0);
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 7. Word search in a grid
# ---------------------------------------------------------------------------------------------

_WORD_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return True if word can be traced through side-adjacent cells of grid, using each cell at most once.
        def solve(grid: list[str], word: str) -> bool:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            r, c = int(data[0]), int(data[1])
            grid = data[2 : 2 + r]
            q = int(data[2 + r])
            words = data[3 + r : 3 + r + q]
            print("\n".join("YES" if solve(grid, w) else "NO" for w in words))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return true if word can be traced through side-adjacent cells of grid, using each cell at most once.
        bool solve(vector<string> grid, const string& word) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int r, c, q;
            cin >> r >> c;
            vector<string> grid(r);
            for (auto& row : grid) cin >> row;
            cin >> q;
            while (q--) {
                string w;
                cin >> w;
                cout << (solve(grid, w) ? "YES" : "NO") << '\n';
            }
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return true if word can be traced through side-adjacent cells of grid, using each cell at most once.
            static boolean solve(char[][] grid, String word) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int r = nextInt();
                int c = nextInt();
                char[][] grid = new char[r][];
                for (int i = 0; i < r; i++) grid[i] = next().toCharArray();
                int q = nextInt();
                StringBuilder sb = new StringBuilder();
                for (int k = 0; k < q; k++) sb.append(solve(grid, next()) ? "YES" : "NO").append('\n');
                System.out.print(sb);
            }
        }
    """,
}

_WORD_S, _WORD_X = _progs(
    _WORD_T,
    default={"python": "return False", "cpp": "return false;", "java": "return false;"},
    helpers={
        "cpp": r"""
            bool trace(vector<string>& g, const string& w, int i, int r, int c) {
                if (r < 0 || c < 0 || r >= (int)g.size() || c >= (int)g[0].size() || g[r][c] != w[i]) return false;
                if (i + 1 == (int)w.size()) return true;
                char keep = g[r][c];
                g[r][c] = '#';  // mark as used on this path
                bool ok = trace(g, w, i + 1, r + 1, c) || trace(g, w, i + 1, r - 1, c) ||
                          trace(g, w, i + 1, r, c + 1) || trace(g, w, i + 1, r, c - 1);
                g[r][c] = keep;
                return ok;
            }
        """,
        "java": r"""
            static boolean trace(char[][] g, String w, int i, int r, int c) {
                if (r < 0 || c < 0 || r >= g.length || c >= g[0].length || g[r][c] != w.charAt(i)) return false;
                if (i + 1 == w.length()) return true;
                char keep = g[r][c];
                g[r][c] = '#';  // mark as used on this path
                boolean ok = trace(g, w, i + 1, r + 1, c) || trace(g, w, i + 1, r - 1, c)
                        || trace(g, w, i + 1, r, c + 1) || trace(g, w, i + 1, r, c - 1);
                g[r][c] = keep;
                return ok;
            }
        """,
    },
    body={
        "python": r"""
            rows, cols = len(grid), len(grid[0])
            if len(word) > rows * cols:
                return False
            have: dict[str, int] = {}
            for row in grid:
                for ch in row:
                    have[ch] = have.get(ch, 0) + 1
            for ch in set(word):
                if word.count(ch) > have.get(ch, 0):
                    return False  # not enough letters anywhere: skip the search
            if have[word[0]] > have[word[-1]]:
                word = word[::-1]  # start from the rarer end: far fewer starting cells
            g = [list(row) for row in grid]

            def trace(i: int, r: int, c: int) -> bool:
                if r < 0 or c < 0 or r >= rows or c >= cols or g[r][c] != word[i]:
                    return False
                if i + 1 == len(word):
                    return True
                g[r][c] = "#"  # mark as used on this path
                ok = trace(i + 1, r + 1, c) or trace(i + 1, r - 1, c) or trace(i + 1, r, c + 1) or trace(i + 1, r, c - 1)
                g[r][c] = word[i]
                return ok

            return any(trace(0, r, c) for r in range(rows) for c in range(cols))
        """,
        "cpp": r"""
            int rows = grid.size(), cols = grid[0].size();
            if ((int)word.size() > rows * cols) return false;
            int have[128] = {0}, need[128] = {0};
            for (auto& row : grid)
                for (char ch : row) have[(int)ch]++;
            for (char ch : word) need[(int)ch]++;
            for (int ch = 0; ch < 128; ch++)
                if (need[ch] > have[ch]) return false;  // not enough letters anywhere
            string w = word;
            if (have[(int)w.front()] > have[(int)w.back()]) reverse(w.begin(), w.end());  // start from the rarer end
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++)
                    if (trace(grid, w, 0, r, c)) return true;
            return false;
        """,
        "java": r"""
            int rows = grid.length, cols = grid[0].length;
            if (word.length() > rows * cols) return false;
            int[] have = new int[128], need = new int[128];
            for (char[] row : grid)
                for (char ch : row) have[ch]++;
            for (char ch : word.toCharArray()) need[ch]++;
            for (int ch = 0; ch < 128; ch++)
                if (need[ch] > have[ch]) return false;  // not enough letters anywhere
            String w = word;
            if (have[w.charAt(0)] > have[w.charAt(w.length() - 1)]) w = new StringBuilder(w).reverse().toString();
            for (int r = 0; r < rows; r++)
                for (int c = 0; c < cols; c++)
                    if (trace(grid, w, 0, r, c)) return true;
            return false;
        """,
    },
)


def _word_big():
    rnd = random.Random(1307)
    out = []
    # Mostly 'a' with a few other letters: many partial paths before a verdict.
    g = [["a"] * 6 for _ in range(6)]
    g[5][5] = "b"
    g[0][0] = "c"
    g[2][3] = "b"
    words = ["a" * 14 + "b", "c" + "a" * 13 + "b", "b" + "a" * 13 + "c", "a" * 15, "ab" * 7 + "a", "c" + "a" * 14,
             "aab" + "a" * 12, "b" + "a" * 12 + "bc", "a" * 7 + "c" + "a" * 7, "c" + "a" * 6 + "b" + "a" * 6 + "b"]
    out.append("6 6\n" + "\n".join("".join(r) for r in g) + f"\n{len(words)}\n" + "\n".join(words))
    # Random two-letter grid, random words of length 15.
    g = ["".join(rnd.choice("xy") for _ in range(6)) for _ in range(6)]
    words = ["".join(rnd.choice("xy") for _ in range(15)) for _ in range(10)]
    out.append("6 6\n" + "\n".join(g) + "\n10\n" + "\n".join(words))
    return out


# ---------------------------------------------------------------------------------------------
# 8. Sudoku solver
# ---------------------------------------------------------------------------------------------

_SUDOKU_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Fill every 0 in the 9x9 grid (row-major list of 81 ints) in place so the puzzle is solved.
        def solve(grid: list[int]) -> None:
            <<BODY>>


        def main() -> None:
            grid = [int(x) for x in sys.stdin.read().split()[:81]]
            solve(grid)
            print("\n".join(" ".join(map(str, grid[r * 9 : r * 9 + 9])) for r in range(9)))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Fill every 0 in the 9x9 grid (row-major, 81 cells) in place so the puzzle is solved.
        void solve(vector<int>& grid) {
            <<BODY>>
        }

        int main() {
            vector<int> grid(81);
            for (auto& x : grid) cin >> x;
            solve(grid);
            for (int r = 0; r < 9; r++)
                for (int c = 0; c < 9; c++) cout << grid[r * 9 + c] << (c == 8 ? '\n' : ' ');
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Fill every 0 in the 9x9 grid (row-major, 81 cells) in place so the puzzle is solved.
            static void solve(int[] grid) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int[] grid = new int[81];
                for (int i = 0; i < 81; i++) grid[i] = nextInt();
                solve(grid);
                StringBuilder sb = new StringBuilder();
                for (int r = 0; r < 9; r++)
                    for (int c = 0; c < 9; c++) sb.append(grid[r * 9 + c]).append(c == 8 ? '\n' : ' ');
                System.out.print(sb);
            }
        }
    """,
}

_SUDOKU_S, _SUDOKU_X = _progs(
    _SUDOKU_T,
    default={"python": "return None", "cpp": "return;", "java": "return;"},
    helpers={
        "cpp": r"""
            // used[0][r], used[1][c], used[2][b]: bitmask of digits already in that row, column, box.
            int used[3][9];

            bool fill(vector<int>& g) {
                int best = -1, bestMask = 0, bestCount = 10;
                for (int i = 0; i < 81; i++) {
                    if (g[i]) continue;
                    int r = i / 9, c = i % 9, b = (r / 3) * 3 + c / 3;
                    int mask = ~(used[0][r] | used[1][c] | used[2][b]) & 0x3FE;
                    int k = __builtin_popcount(mask);
                    if (k < bestCount) {
                        bestCount = k;
                        best = i;
                        bestMask = mask;
                        if (k <= 1) break;
                    }
                }
                if (best < 0) return true;  // no empty cell left
                int r = best / 9, c = best % 9, b = (r / 3) * 3 + c / 3;
                for (int d = 1; d <= 9; d++) {
                    if (!(bestMask >> d & 1)) continue;
                    g[best] = d;
                    used[0][r] ^= 1 << d; used[1][c] ^= 1 << d; used[2][b] ^= 1 << d;
                    if (fill(g)) return true;
                    used[0][r] ^= 1 << d; used[1][c] ^= 1 << d; used[2][b] ^= 1 << d;
                    g[best] = 0;
                }
                return false;
            }
        """,
        "java": r"""
            // used[0][r], used[1][c], used[2][b]: bitmask of digits already in that row, column, box.
            static int[][] used = new int[3][9];

            static boolean fill(int[] g) {
                int best = -1, bestMask = 0, bestCount = 10;
                for (int i = 0; i < 81; i++) {
                    if (g[i] != 0) continue;
                    int r = i / 9, c = i % 9, b = (r / 3) * 3 + c / 3;
                    int mask = ~(used[0][r] | used[1][c] | used[2][b]) & 0x3FE;
                    int k = Integer.bitCount(mask);
                    if (k < bestCount) {
                        bestCount = k;
                        best = i;
                        bestMask = mask;
                        if (k <= 1) break;
                    }
                }
                if (best < 0) return true;  // no empty cell left
                int r = best / 9, c = best % 9, b = (r / 3) * 3 + c / 3;
                for (int d = 1; d <= 9; d++) {
                    if ((bestMask >> d & 1) == 0) continue;
                    g[best] = d;
                    used[0][r] ^= 1 << d; used[1][c] ^= 1 << d; used[2][b] ^= 1 << d;
                    if (fill(g)) return true;
                    used[0][r] ^= 1 << d; used[1][c] ^= 1 << d; used[2][b] ^= 1 << d;
                    g[best] = 0;
                }
                return false;
            }
        """,
    },
    body={
        "python": r"""
            rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
            empty: list[int] = []
            for i, d in enumerate(grid):
                r, c = divmod(i, 9)
                if d:
                    rows[r] |= 1 << d
                    cols[c] |= 1 << d
                    boxes[r // 3 * 3 + c // 3] |= 1 << d
                else:
                    empty.append(i)

            def fill() -> bool:
                # Pick the empty cell with the fewest legal digits (fail fast, branch least).
                best, best_mask, best_count = -1, 0, 10
                for i in empty:
                    if grid[i]:
                        continue
                    r, c = divmod(i, 9)
                    mask = ~(rows[r] | cols[c] | boxes[r // 3 * 3 + c // 3]) & 0x3FE
                    k = bin(mask).count("1")
                    if k < best_count:
                        best, best_mask, best_count = i, mask, k
                        if k <= 1:
                            break
                if best < 0:
                    return True  # no empty cell left
                r, c = divmod(best, 9)
                b = r // 3 * 3 + c // 3
                for d in range(1, 10):
                    if best_mask >> d & 1:
                        bit = 1 << d
                        grid[best] = d
                        rows[r] ^= bit
                        cols[c] ^= bit
                        boxes[b] ^= bit
                        if fill():
                            return True
                        rows[r] ^= bit
                        cols[c] ^= bit
                        boxes[b] ^= bit
                        grid[best] = 0
                return False

            fill()
        """,
        "cpp": r"""
            memset(used, 0, sizeof used);
            for (int i = 0; i < 81; i++) {
                if (!grid[i]) continue;
                int r = i / 9, c = i % 9, b = (r / 3) * 3 + c / 3;
                used[0][r] |= 1 << grid[i]; used[1][c] |= 1 << grid[i]; used[2][b] |= 1 << grid[i];
            }
            fill(grid);
        """,
        "java": r"""
            used = new int[3][9];
            for (int i = 0; i < 81; i++) {
                if (grid[i] == 0) continue;
                int r = i / 9, c = i % 9, b = (r / 3) * 3 + c / 3;
                used[0][r] |= 1 << grid[i]; used[1][c] |= 1 << grid[i]; used[2][b] |= 1 << grid[i];
            }
            fill(grid);
        """,
    },
)

_SUDOKU_TESTS = [
    # 45 clues: plenty of forced cells, a gentle first example.
    """4 6 0 7 2 1 9 0 0
0 9 0 6 4 0 0 0 1
2 0 0 9 0 0 6 4 5
0 0 6 3 0 7 0 0 9
1 3 0 0 8 9 0 5 0
0 0 0 2 5 0 0 1 7
6 0 2 8 7 0 5 9 4
7 0 0 5 0 4 0 6 2
9 5 0 1 0 2 8 0 0""",
    """0 0 6 0 0 9 7 5 0
0 9 0 0 0 0 0 0 6
7 0 2 6 4 8 0 9 0
6 0 5 0 0 0 0 0 9
3 4 0 0 2 1 0 0 0
0 1 9 0 0 0 0 4 0
0 2 1 7 0 6 9 3 4
0 0 0 1 0 0 0 6 0
8 6 7 0 0 0 0 2 1""",
    # Already solved: nothing to do.
    """4 6 5 7 2 1 9 3 8
3 9 8 6 4 5 7 2 1
2 7 1 9 3 8 6 4 5
5 2 6 3 1 7 4 8 9
1 3 7 4 8 9 2 5 6
8 4 9 2 5 6 3 1 7
6 1 2 8 7 3 5 9 4
7 8 3 5 9 4 1 6 2
9 5 4 1 6 2 8 7 3""",
    # A single blank cell.
    """4 6 5 7 2 1 9 3 8
3 9 8 6 4 5 7 2 1
2 7 1 9 3 8 6 4 5
5 2 6 3 1 7 4 8 9
1 3 7 4 0 9 2 5 6
8 4 9 2 5 6 3 1 7
6 1 2 8 7 3 5 9 4
7 8 3 5 9 4 1 6 2
9 5 4 1 6 2 8 7 3""",
    """0 4 8 7 0 9 6 0 1
2 0 0 0 8 0 0 0 9
7 0 5 0 0 0 0 0 0
8 7 9 5 0 0 0 0 0
0 0 1 6 0 3 0 0 0
6 3 0 0 0 0 1 0 0
0 0 0 0 0 8 0 9 0
0 0 7 0 2 0 0 0 0
9 5 2 1 0 0 0 0 8""",
    """0 0 0 7 0 0 5 4 0
0 0 5 9 2 0 0 0 0
1 0 0 0 3 4 0 6 0
4 9 3 0 6 0 0 5 0
0 0 0 0 4 0 2 0 0
0 0 0 0 0 0 3 9 0
0 2 4 0 7 0 0 0 0
0 0 6 0 0 0 4 0 9
0 0 0 0 0 0 0 1 0""",
    """0 0 0 9 0 6 0 3 0
0 0 5 0 0 0 0 0 0
2 7 0 0 0 0 0 0 0
0 0 6 0 7 2 8 0 5
0 0 0 0 0 0 2 0 1
0 0 0 5 4 0 0 6 0
0 0 8 7 0 0 0 0 0
0 0 0 6 0 0 3 9 0
7 0 9 0 0 1 0 0 0""",
    # 22 clues: needs real search.
    """6 0 0 3 0 8 0 0 0
0 0 0 0 0 0 4 5 0
0 0 7 6 0 0 0 0 0
0 3 2 7 4 0 0 0 0
0 0 0 0 0 0 0 0 1
0 0 8 0 2 0 9 0 0
0 1 0 0 6 0 0 0 0
0 0 0 8 0 0 0 9 0
0 0 0 0 0 1 7 0 4""",
    """0 0 0 8 3 0 0 1 6
0 4 0 2 0 9 0 0 0
0 0 0 0 1 6 0 0 0
0 1 0 0 0 8 0 7 0
0 0 0 0 7 0 0 0 2
0 0 0 0 6 0 5 0 0
0 0 0 0 2 0 0 0 0
0 0 0 0 0 0 7 0 1
3 9 8 0 0 0 0 0 0""",
]

# ---------------------------------------------------------------------------------------------
# 9. Palindrome partitions
# ---------------------------------------------------------------------------------------------

_PALI_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return every way to cut s into palindromic pieces, ordered by piece lengths left to right
        # (the split whose first piece is shorter comes first; ties go to the next piece, and so on).
        def solve(s: str) -> list[list[str]]:
            <<BODY>>


        def main() -> None:
            s = sys.stdin.read().split()[0]
            res = solve(s)
            print("\n".join([str(len(res))] + [" ".join(p) for p in res]))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return every way to cut s into palindromic pieces, ordered by piece lengths left to right
        // (the split whose first piece is shorter comes first; ties go to the next piece, and so on).
        vector<vector<string>> solve(const string& s) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            string s;
            cin >> s;
            auto res = solve(s);
            string out = to_string(res.size()) + "\n";
            for (auto& p : res) {
                for (int i = 0; i < (int)p.size(); i++) out += (i ? " " : "") + p[i];
                out += "\n";
            }
            cout << out;
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return every way to cut s into palindromic pieces, ordered by piece lengths left to right
            // (the split whose first piece is shorter comes first; ties go to the next piece, and so on).
            static List<List<String>> solve(String s) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                String s = next();
                List<List<String>> res = solve(s);
                StringBuilder sb = new StringBuilder();
                sb.append(res.size()).append('\n');
                for (List<String> p : res) sb.append(String.join(" ", p)).append('\n');
                System.out.print(sb);
            }
        }
    """,
}

_PALI_S, _PALI_X = _progs(
    _PALI_T,
    default={"python": "return []", "cpp": "return {};", "java": "return new ArrayList<>();"},
    helpers={
        "cpp": r"""
            void cut(const string& s, const vector<vector<bool>>& pal, int i, vector<string>& cur, vector<vector<string>>& res) {
                if (i == (int)s.size()) {
                    res.push_back(cur);
                    return;
                }
                for (int j = i; j < (int)s.size(); j++) {
                    if (!pal[i][j]) continue;
                    cur.push_back(s.substr(i, j - i + 1));
                    cut(s, pal, j + 1, cur, res);
                    cur.pop_back();
                }
            }
        """,
        "java": r"""
            static void cut(String s, boolean[][] pal, int i, ArrayList<String> cur, List<List<String>> res) {
                if (i == s.length()) {
                    res.add(new ArrayList<>(cur));
                    return;
                }
                for (int j = i; j < s.length(); j++) {
                    if (!pal[i][j]) continue;
                    cur.add(s.substring(i, j + 1));
                    cut(s, pal, j + 1, cur, res);
                    cur.remove(cur.size() - 1);
                }
            }
        """,
    },
    body={
        "python": r"""
            n = len(s)
            # pal[i][j]: s[i..j] reads the same both ways. Filled from short spans to long ones.
            pal = [[False] * n for _ in range(n)]
            for i in range(n - 1, -1, -1):
                for j in range(i, n):
                    pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])
            res: list[list[str]] = []
            cur: list[str] = []

            def cut(i: int) -> None:
                if i == n:
                    res.append(cur[:])
                    return
                for j in range(i, n):
                    if pal[i][j]:
                        cur.append(s[i : j + 1])
                        cut(j + 1)
                        cur.pop()

            cut(0)
            return res
        """,
        "cpp": r"""
            int n = s.size();
            vector<vector<bool>> pal(n, vector<bool>(n, false));
            for (int i = n - 1; i >= 0; i--)
                for (int j = i; j < n; j++) pal[i][j] = s[i] == s[j] && (j - i < 2 || pal[i + 1][j - 1]);
            vector<vector<string>> res;
            vector<string> cur;
            cut(s, pal, 0, cur, res);
            return res;
        """,
        "java": r"""
            int n = s.length();
            boolean[][] pal = new boolean[n][n];
            for (int i = n - 1; i >= 0; i--)
                for (int j = i; j < n; j++) pal[i][j] = s.charAt(i) == s.charAt(j) && (j - i < 2 || pal[i + 1][j - 1]);
            List<List<String>> res = new ArrayList<>();
            cut(s, pal, 0, new ArrayList<>(), res);
            return res;
        """,
    },
)

# ---------------------------------------------------------------------------------------------
# 10. Split weights into k equal groups
# ---------------------------------------------------------------------------------------------

_VANS_T = {
    "python": r"""
        import sys

        <<HELPERS>>

        # Return True if all weights can be split into k groups with exactly equal totals.
        def solve(weights: list[int], k: int) -> bool:
            <<BODY>>


        def main() -> None:
            data = sys.stdin.read().split()
            t = int(data[0])
            pos = 1
            out = []
            for _ in range(t):
                n, k = int(data[pos]), int(data[pos + 1])
                weights = [int(x) for x in data[pos + 2 : pos + 2 + n]]
                pos += 2 + n
                out.append("YES" if solve(weights, k) else "NO")
            print("\n".join(out))


        main()
    """,
    "cpp": r"""
        #include <bits/stdc++.h>
        using namespace std;

        <<HELPERS>>

        // Return true if all weights can be split into k groups with exactly equal totals.
        bool solve(vector<int> weights, int k) {
            <<BODY>>
        }

        int main() {
            ios::sync_with_stdio(false);
            cin.tie(nullptr);
            int t;
            cin >> t;
            while (t--) {
                int n, k;
                cin >> n >> k;
                vector<int> weights(n);
                for (auto& w : weights) cin >> w;
                cout << (solve(weights, k) ? "YES" : "NO") << '\n';
            }
        }
    """,
    "java": r"""
        import java.io.*;
        import java.util.*;

        public class Main {
            <<JIO>>

            <<HELPERS>>

            // Return true if all weights can be split into k groups with exactly equal totals.
            static boolean solve(int[] weights, int k) {
                <<BODY>>
            }

            public static void main(String[] args) throws IOException {
                openInput();
                int t = nextInt();
                StringBuilder sb = new StringBuilder();
                while (t-- > 0) {
                    int n = nextInt();
                    int k = nextInt();
                    int[] weights = new int[n];
                    for (int i = 0; i < n; i++) weights[i] = nextInt();
                    sb.append(solve(weights, k) ? "YES" : "NO").append('\n');
                }
                System.out.print(sb);
            }
        }
    """,
}

_VANS_S, _VANS_X = _progs(
    _VANS_T,
    default={"python": "return False", "cpp": "return false;", "java": "return false;"},
    helpers={},
    body={
        "python": r"""
            total = sum(weights)
            if total % k:
                return False
            cap = total // k
            if max(weights) > cap:
                return False
            n = len(weights)
            # fill[mask] = load of the van being packed after packing the parcels in mask (vans fill one by one),
            # or -1 if that set of parcels can't be packed that way.
            fill = [-1] * (1 << n)
            fill[0] = 0
            for mask in range(1 << n):
                cur = fill[mask]
                if cur < 0:
                    continue
                for i in range(n):
                    bit = 1 << i
                    if not mask & bit and fill[mask | bit] < 0 and cur + weights[i] <= cap:
                        fill[mask | bit] = (cur + weights[i]) % cap
            return fill[-1] == 0
        """,
        "cpp": r"""
            long long total = 0;
            for (int w : weights) total += w;
            if (total % k) return false;
            int cap = total / k;
            if (*max_element(weights.begin(), weights.end()) > cap) return false;
            int n = weights.size();
            // fill[mask] = load of the van being packed after packing the parcels in mask, or -1 if impossible.
            vector<int> fill(1 << n, -1);
            fill[0] = 0;
            for (int mask = 0; mask < (1 << n); mask++) {
                if (fill[mask] < 0) continue;
                for (int i = 0; i < n; i++) {
                    int nxt = mask | (1 << i);
                    if (nxt != mask && fill[nxt] < 0 && fill[mask] + weights[i] <= cap) fill[nxt] = (fill[mask] + weights[i]) % cap;
                }
            }
            return fill[(1 << n) - 1] == 0;
        """,
        "java": r"""
            long total = 0;
            int big = 0;
            for (int w : weights) {
                total += w;
                big = Math.max(big, w);
            }
            if (total % k != 0) return false;
            int cap = (int) (total / k);
            if (big > cap) return false;
            int n = weights.length;
            // fill[mask] = load of the van being packed after packing the parcels in mask, or -1 if impossible.
            int[] fill = new int[1 << n];
            Arrays.fill(fill, -1);
            fill[0] = 0;
            for (int mask = 0; mask < (1 << n); mask++) {
                if (fill[mask] < 0) continue;
                for (int i = 0; i < n; i++) {
                    int nxt = mask | (1 << i);
                    if (nxt != mask && fill[nxt] < 0 && fill[mask] + weights[i] <= cap) fill[nxt] = (fill[mask] + weights[i]) % cap;
                }
            }
            return fill[(1 << n) - 1] == 0;
        """,
    },
)


def _vans_big():
    rnd = random.Random(4421)
    cases = []
    # YES cases built by splitting equal totals; NO cases by nudging one weight.
    for _ in range(3):
        k = rnd.choice([2, 3, 4, 5])
        groups = [[] for _ in range(k)]
        sizes = [16 // k] * k
        for i in range(16 - sum(sizes)):
            sizes[i] += 1
        cap = rnd.randint(3000, 9000)
        for g, size in zip(groups, sizes):
            cuts = sorted(rnd.sample(range(1, cap), size - 1))
            parts = [b - a for a, b in zip([0] + cuts, cuts + [cap])]
            g.extend(parts)
        w = [x for g in groups for x in g]
        rnd.shuffle(w)
        cases.append((w, k))
        w2 = w[:]
        i, j = rnd.sample(range(16), 2)
        w2[i] += 37
        w2[j] -= 37 if w2[j] > 37 else 0
        if w2[j] == w[j]:
            w2[i] -= 37
            w2[i] += k  # keep total divisible
        rnd.shuffle(w2)
        cases.append((w2, k))
    text = f"{len(cases)}\n" + "\n".join(f"{len(w)} {k}\n{' '.join(map(str, w))}" for w, k in cases)
    return [text]


PROBLEMS = [
    problem(
        id="spice-jar-every-mix",
        title="Every mix of spice jars",
        difficulty="easy",
        track="dsa",
        patterns=["backtracking", "recursion"],
        related=["algo-rec-backtracking", "algo-rec-basics"],
        statement="""
            A tea stall owner keeps `n` spice jars, each marked with a different number (a code for cardamom, ginger,
            clove and so on). She wants to try **every possible mix**, from plain tea with no spice at all up to all
            `n` jars together.

            List every subset of the jar codes. Write each subset with its codes in **increasing order**, and list
            the subsets in **lexicographic order**: compare two subsets code by code from the left; the first
            difference decides, and if one subset is a prefix of the other, the shorter one comes first. So the
            empty subset is always first.
        """,
        input_format="""
            The first line has `n`. The second line has `n` distinct integers: the jar codes.
        """,
        output_format="""
            First print the number of subsets. Then print one subset per line: its size `k`, followed by its `k`
            codes in increasing order (the empty subset is the line `0`).
        """,
        constraints=["1 ≤ n ≤ 10", "-100 ≤ code ≤ 100, all codes distinct"],
        hints=[
            "Sort the codes first. Then every subset you build left to right is already in increasing order.",
            "Think of a function `go(start)`: the current partial subset is a valid answer by itself; then try adding each code from `start` onwards.",
            "Record the current subset *before* the loop, add `codes[i]`, recurse with `go(i + 1)`, then remove it again. That order of recording gives exactly the lexicographic order.",
        ],
        approach="""
            Sort the codes. Build subsets with a recursive `go(start)` that holds a current list `cur`:

            1. `cur` itself is a subset, so record it.
            2. For each `i` from `start` to `n - 1`: push `codes[i]`, call `go(i + 1)`, pop it.

            Because the next code always comes from a later index, each subset is produced exactly once and its
            codes are increasing. Recording `cur` before extending it means a prefix is printed before anything
            that extends it, and trying smaller codes first means smaller next elements come first: that is
            precisely lexicographic order, with no sorting of the output needed.

            There are `2^n` subsets and copying each costs up to `n`, so the work is **O(n · 2^n)**, which is also
            the size of the output, so nothing faster is possible. A common trap is forgetting to pop after the
            recursive call, which leaks elements into later subsets; another is starting the loop at `0`
            instead of `start`, which produces duplicates in different orders.
        """,
        complexity="O(n · 2^n) time, O(n) extra space besides the output",
        starter=_SUBSETS_S,
        solution=_SUBSETS_X,
        tests=[
            "3\n4 1 7",
            "2\n-5 7",
            "1\n42",
            "4\n10 -10 0 5",
            "5\n9 3 7 1 5",
            "3\n-1 -2 -3",
            "10\n100 -100 50 -50 0 1 -1 2 -2 3",
            "8\n8 7 6 5 4 3 2 1",
        ],
    ),
    problem(
        id="station-queue-every-order",
        title="Every order of a queue",
        difficulty="easy",
        track="dsa",
        patterns=["backtracking", "recursion"],
        related=["algo-rec-backtracking"],
        statement="""
            At a small railway station, `n` passengers with different ticket numbers reach the counter at the same
            moment. The station master, curious, wants to write down **every order** in which they could stand in
            the queue.

            Print every ordering (permutation) of the ticket numbers, in **lexicographic order**: compare two
            orderings number by number from the left, and the first difference decides.
        """,
        input_format="""
            The first line has `n`. The second line has `n` distinct integers: the ticket numbers, in any order.
        """,
        output_format="""
            First print the number of orderings. Then print each ordering on its own line, numbers separated by
            spaces.
        """,
        constraints=["1 ≤ n ≤ 7", "-1000 ≤ ticket ≤ 1000, all distinct"],
        hints=[
            "Fill the queue one position at a time. Which passengers can still stand in the next position?",
            "Keep a `used` array. For the next position try every unused passenger, recurse, then mark them unused again.",
            "If you sort the numbers first and always try the smaller unused number first, the orderings come out already in lexicographic order.",
        ],
        approach="""
            Sort the numbers, then fill positions left to right. A recursive `go()` keeps the current partial
            queue `cur` and a boolean `used[i]` for each passenger. When `cur` has all `n` numbers, record a copy.
            Otherwise loop over `i = 0..n-1`; for each unused `i`, mark it, push it, recurse, then pop it and
            unmark it (that undo step is the "back" in backtracking).

            Every ordering appears exactly once because each position takes each unused number exactly once.
            Because the candidates for each position are tried from smallest to largest, the orderings are
            produced in lexicographic order, so no final sort is needed.

            There are `n!` orderings, each of length `n`, so the time is **O(n · n!)**, matching the output size.
            The recursion depth is only `n`. A frequent bug is forgetting to reset `used[i]` after the call, which
            makes later branches think a passenger is already standing in the queue. Another is skipping the sort
            and printing orders that are correct but not in the required order.
        """,
        complexity="O(n · n!) time, O(n) extra space besides the output",
        starter=_PERM_S,
        solution=_PERM_X,
        tests=[
            "3\n5 2 8",
            "2\n-4 9",
            "1\n0",
            "4\n4 3 2 1",
            "3\n-1 0 1",
            "5\n50 10 40 20 30",
            "7\n7 -7 3 -3 1000 -1000 0",
            "6\n2 4 6 8 10 12",
        ],
    ),
    problem(
        id="metro-fare-token-mixes",
        title="Paying a fare with reusable token values",
        difficulty="medium",
        track="dsa",
        patterns=["backtracking", "recursion"],
        related=["algo-rec-backtracking"],
        statement="""
            A metro card machine accepts tokens of `n` different values, and you have as many tokens of each value
            as you like. The fare is exactly `target` rupees.

            List every **different collection** of tokens whose values add up to exactly `target`. Two collections
            are the same if they use the same values the same number of times (order doesn't matter). Write each
            collection with its values in **non-decreasing order**, and list the collections in
            **lexicographic order** (compare value by value from the left; if one is a prefix of the other, the
            shorter comes first).
        """,
        input_format="""
            The first line has `n` and `target`. The second line has `n` distinct integers: the token values.
        """,
        output_format="""
            First print the number of collections (it may be `0`). Then print one collection per line: its size
            `k`, then its `k` values in non-decreasing order.
        """,
        constraints=["1 ≤ n ≤ 12", "2 ≤ value ≤ 40, all distinct", "1 ≤ target ≤ 30"],
        hints=[
            "To avoid listing `2 3` and `3 2` as different, only ever add values that are at least as large as the last one you added.",
            "Sort the values. Recurse with `(start, left)`: you may use any value from index `start` on, and `left` rupees remain.",
            "When you pick value `i`, recurse with start `i` (not `i + 1`) because it may be used again. Since the values are sorted, stop the loop as soon as a value exceeds `left`.",
        ],
        approach="""
            Sort the token values. Define `go(start, left)` with a current list `cur`:

            - if `left == 0`, record `cur`;
            - otherwise, for `i` from `start` while `values[i] <= left`: push `values[i]`, call
              `go(i, left - values[i])`, pop.

            Passing `i` rather than `i + 1` allows reuse, and never going back below `start` keeps each collection
            non-decreasing, so each multiset is generated exactly once. Trying values in increasing order means
            the collections appear in lexicographic order straight away.

            The early `break` when a value is bigger than what's left is the key pruning: sorted input means every
            later value is too big as well. The running time is proportional to the number of nodes in the search
            tree, which is bounded by the number of partial collections (small for `target ≤ 30`), times the cost
            of copying each answer.

            Traps: recursing with `i + 1` (forbids reuse), recursing with `0` (creates permutations of the same
            collection), and forgetting the `0` line when no collection exists.
        """,
        complexity="Proportional to the number of partial collections explored, times target for copying",
        starter=_COMBO_S,
        solution=_COMBO_X,
        tests=[
            "3 9\n2 4 5",
            "2 7\n4 6",
            "1 10\n2",
            "1 9\n2",
            "4 12\n6 4 3 2",
            "3 1\n2 3 4",
            "5 30\n10 15 6 5 3",
            "12 30\n2 3 4 5 6 7 8 9 10 11 12 13",
            "6 25\n40 25 13 12 7 5",
            "2 30\n30 2",
        ],
    ),
    problem(
        id="balanced-bracket-strings-all",
        title="All balanced bracket strings",
        difficulty="medium",
        track="dsa",
        patterns=["backtracking", "recursion", "strings"],
        related=["algo-rec-backtracking"],
        statement="""
            A code editor's test team wants every possible way to write `n` pairs of round brackets so that the
            result is **balanced**: reading left to right, the number of `)` never exceeds the number of `(` seen so
            far, and at the end both counts are `n`.

            Print all such strings in **lexicographic order**, where `(` comes before `)`.
        """,
        input_format="A single integer `n`.",
        output_format="""
            First print how many balanced strings there are. Then print each string on its own line.
        """,
        constraints=["1 ≤ n ≤ 8"],
        hints=[
            "Build the string one character at a time. When is adding `(` allowed? When is adding `)` allowed?",
            "Track how many `(` and `)` you've placed. You can add `(` while you have fewer than `n`, and `)` only while it stays below the count of `(`.",
            "Try `(` before `)` at every step and the strings come out in lexicographic order without sorting.",
        ],
        approach="""
            Generating all `2^(2n)` strings and filtering is wasteful. Instead build only valid prefixes. Keep the
            counts `open` and `close` of brackets placed so far:

            - add `(` if `open < n`;
            - add `)` if `close < open` (so the prefix never dips below zero).

            When the length reaches `2n`, the string is balanced: both counts are `n` and no prefix ever had more
            closes than opens. Every balanced string is reached by exactly one path of choices, and every leaf is
            valid, so no work is thrown away.

            Since `(` is tried before `)` at each position and `(` sorts before `)`, the output appears in
            lexicographic order.

            The number of answers is the Catalan number `C(n)` (1430 for `n = 8`), and each costs `O(n)` to copy,
            so the total is **O(n · C(n))**. A common mistake is allowing `)` when `close < n` instead of
            `close < open`, which produces strings like `)(`.
        """,
        complexity="O(n · C(n)) time where C(n) is the n-th Catalan number",
        starter=_PAREN_S,
        solution=_PAREN_X,
        tests=["3", "1", "2", "4", "5", "6", "7", "8"],
    ),
    problem(
        id="keypad-digit-word-spellings",
        title="Words a keypad number can spell",
        difficulty="easy",
        track="dsa",
        patterns=["backtracking", "recursion", "strings"],
        related=["algo-rec-backtracking"],
        statement="""
            Old feature phones put letters on the number keys: `2` is `abc`, `3` is `def`, `4` is `ghi`, `5` is
            `jkl`, `6` is `mno`, `7` is `pqrs`, `8` is `tuv` and `9` is `wxyz`. A shop wants a catchy word for its
            phone extension, so it needs every word the extension could spell.

            Given a string of digits (each from `2` to `9`), choose one letter for each digit, in order. Print every
            resulting word in **lexicographic order**.
        """,
        input_format="A single string of digits, each between `2` and `9`.",
        output_format="""
            First print the number of words. Then print each word on its own line.
        """,
        constraints=["1 ≤ length ≤ 6"],
        hints=[
            "The word has one letter per digit. For the first digit you have 3 or 4 choices, and for each of those, choices for the next digit...",
            "Recurse on the position `i`: try each letter of the key for `digits[i]`, then move to `i + 1`.",
            "Each key's letters are already in alphabetical order, so trying them in that order produces the words in lexicographic order.",
        ],
        approach="""
            This is a product of small choices: position `i` can be any letter on key `digits[i]`. A recursive
            `go(i)` with a buffer `cur` does exactly that: when `i` equals the length, record `cur`; otherwise for
            each letter of the key, put it at position `i` and call `go(i + 1)`.

            Every word is produced exactly once, since a word is a sequence of independent choices. All words have
            the same length and the letters on every key are in alphabetical order, so trying letters in that order
            yields lexicographic order directly.

            With `L` digits there are at most `4^L` words (4096 for `L = 6`), each of length `L`, so the work is
            **O(L · 4^L)**, the size of the output. The same can be done iteratively by growing a list of prefixes
            one digit at a time. A small trap: keys `7` and `9` have **four** letters; a hard-coded "3 letters per
            key" assumption silently drops words.
        """,
        complexity="O(L · 4^L) time for L digits",
        starter=_KEYPAD_S,
        solution=_KEYPAD_X,
        tests=["86", "7", "9", "22", "79", "468", "2345", "777999", "8642", "56"],
    ),
    problem(
        id="peaceful-queens-board-count",
        title="Peaceful queens on a square board",
        difficulty="medium",
        track="dsa",
        patterns=["backtracking", "bitmask"],
        related=["algo-rec-constraint"],
        statement="""
            A chess club runs a puzzle night. On an `n × n` board, place `n` queens so that **no two queens attack
            each other**: no two share a row, a column or a diagonal.

            Count the number of different placements. Two placements differ if some square holds a queen in one but
            not in the other (rotations and reflections count as different).
        """,
        input_format="A single integer `n`.",
        output_format="Print the number of peaceful placements.",
        constraints=["1 ≤ n ≤ 12"],
        hints=[
            "Each row holds exactly one queen. Place them row by row and only try columns that are still safe.",
            "A square `(r, c)` is attacked through its column `c`, its diagonal `r - c` and its anti-diagonal `r + c`. Keep three sets of attacked lines.",
            "For speed, keep the attacked columns and diagonals of the *current row* as bitmasks; when you go down one row, shift the diagonal masks left and right by one.",
        ],
        approach="""
            Every row needs exactly one queen, so place queens row by row. For row `r`, try each column that is not
            attacked; mark that column and both diagonals as attacked, recurse to the next row, then undo. When all
            rows are filled, count one placement. This prunes huge parts of the search: a bad choice is abandoned
            as soon as some row has no safe square.

            The bitmask version is the fastest simple form. Keep `cols`, `d1`, `d2` as masks of squares attacked in
            the current row. The free squares are `full & ~(cols | d1 | d2)`; take them one by one with
            `bit = free & -free`. Moving to the next row, the left-going diagonals shift left by one and the
            right-going ones shift right by one, which is why the call passes `(d1 | bit) << 1` and
            `(d2 | bit) >> 1`.

            The running time is roughly proportional to the number of search nodes, which is far below `n!` thanks
            to pruning; `n = 12` (14200 placements) runs in well under a second. Note that `n = 2` and `n = 3` have
            no placement at all, so the answer is `0`; `n = 1` has exactly one.
        """,
        complexity="Exponential, but heavily pruned; about 10^5 to 10^6 search steps for n = 12",
        starter=_QUEENS_S,
        solution=_QUEENS_X,
        tests=["6", "3", "1", "2", "4", "5", "7", "8", "9", "10", "11", "12"],
    ),
    problem(
        id="letter-grid-word-trail",
        title="Tracing words through a letter grid",
        difficulty="medium",
        track="dsa",
        patterns=["backtracking", "dfs", "matrix"],
        related=["algo-rec-constraint"],
        statement="""
            A newspaper puzzle prints an `r × c` grid of lowercase letters. A word is **traceable** if you can start
            on any cell holding its first letter and then step to a cell sharing a side (up, down, left or right) for
            each next letter, **never using the same cell twice** in that word.

            For each of `q` words, print `YES` if it is traceable in the grid and `NO` otherwise. Each word is checked
            on its own: cells used for one word are free again for the next.
        """,
        input_format="""
            The first line has `r` and `c`. The next `r` lines each have a string of `c` lowercase letters. Then a
            line with `q`, followed by `q` lines, each with one lowercase word.
        """,
        output_format="Print `q` lines, each `YES` or `NO`.",
        constraints=["1 ≤ r, c ≤ 6", "1 ≤ q ≤ 10", "1 ≤ word length ≤ 15"],
        hints=[
            "Try every cell as a start. From a cell matching letter `i`, try the four neighbours for letter `i + 1`.",
            "Mark a cell as used while it's on the current path (for example overwrite it with `#`) and restore it when you return. That's what stops a cell being used twice.",
            "Two cheap checks save a lot of time: if the grid doesn't contain enough of some letter, answer `NO` straight away; and if the first letter is more common than the last, search for the reversed word instead.",
        ],
        approach="""
            Depth-first search with backtracking. `trace(i, r, c)` asks: can letters `i..end` be traced starting at
            cell `(r, c)`? It fails if the cell is outside the grid or doesn't hold `word[i]`. If `i` is the last
            index, it succeeds. Otherwise it temporarily marks the cell as used, tries the four neighbours with
            `i + 1`, then restores the cell. The answer is `YES` if `trace(0, r, c)` succeeds for some start cell.

            Marking and restoring is what makes the "no cell twice" rule hold for the current path while leaving
            the grid unchanged for other paths and other words.

            The worst case is about `r·c·3^(L-1)` steps (each step has at most three new directions), which is too
            slow when the grid is full of the same letter. Two prunings fix the practical worst cases: count the
            letters first and reject words that need more of a letter than the grid has, and search from the rarer
            end of the word (a word is traceable exactly when its reverse is). A classic bug is forgetting to
            restore the cell after a failed branch, which makes later searches wrongly fail.
        """,
        complexity="O(r · c · 3^L) in the worst case, far less with the pruning",
        starter=_WORD_S,
        solution=_WORD_X,
        tests=[
            "3 4\nchai\nmesa\nlota\n4\nchai\nseat\nchase\nmasala",
            "2 2\nab\ncd\n3\nabdc\nacdb\nabcd",
            "1 1\nz\n2\nz\nzz",
            "1 5\nrotor\n3\nrotor\nroto\nrotorr",
            "3 3\naaa\naaa\naaa\n3\naaaaaaaaa\naaaaaaaaaa\naaaab",
            "4 4\nkite\nnoon\npata\nlamp\n5\nkite\nnoon\nkitten\nmapa\ntoot",
            "2 3\nabc\ndef\n4\nabcfed\nadebcf\nbe\ncfeb",
            "5 1\nb\na\nn\na\nn\n3\nbanan\nnanab\nbanana",
            "3 3\ncat\nxax\ntac\n3\ncatcat\ntacat\naaa",
        ],
        big=_word_big,
    ),
    problem(
        id="nine-by-nine-digit-fill",
        title="Finish a 9 × 9 digit puzzle",
        difficulty="hard",
        track="dsa",
        patterns=["backtracking", "bitmask", "matrix"],
        related=["algo-rec-constraint"],
        statement="""
            A puzzle magazine prints a `9 × 9` grid split into nine `3 × 3` boxes. Some cells already hold digits
            from `1` to `9`; the empty ones are shown as `0`.

            Fill every empty cell so that each **row**, each **column** and each **3 × 3 box** contains every digit
            from `1` to `9` exactly once. The given puzzle always has **exactly one** solution. Print the finished
            grid.
        """,
        input_format="Nine lines of nine integers each (`0` for an empty cell).",
        output_format="Print the solved grid: nine lines of nine digits separated by spaces.",
        constraints=["every given puzzle is valid and has exactly one solution", "at least 17 cells are filled"],
        hints=[
            "Try the plain method first: find an empty cell, try each digit that doesn't clash with its row, column and box, recurse, and undo if it leads nowhere.",
            "Keep, for every row, column and box, a set (or a 9-bit mask) of digits already used. Then the legal digits for a cell are the ones missing from all three.",
            "Big speed-up: always branch on the empty cell with the **fewest** legal digits. A cell with one option is forced, and a cell with zero options means you can back up at once.",
        ],
        approach="""
            This is constraint search. Keep three arrays of bitmasks: `rows[r]`, `cols[c]` and `boxes[b]`, where bit
            `d` is set if digit `d` already appears there (box index `b = (r/3)*3 + c/3`). For an empty cell, the
            legal digits are the bits missing from all three masks.

            At each step, scan the empty cells and choose the one with the **fewest** legal digits (the
            "minimum remaining values" rule). If it has none, this branch is dead: return and undo. Otherwise try
            each legal digit: write it, set its bit in the three masks, recurse, and if that fails clear the bits
            and the cell again. When no empty cell is left, the grid is solved.

            Correctness comes from trying every legal digit for the chosen cell: if a solution exists, one of those
            branches leads to it. The fewest-options rule doesn't change correctness, but it makes forced moves
            first and spots contradictions early, so even 22-clue puzzles finish in milliseconds in C++ and well
            under a second in Python. Choosing cells in plain reading order instead can blow up to millions of
            steps on sparse puzzles.
        """,
        complexity="Exponential in the worst case; tiny in practice with bitmasks and the fewest-options rule",
        starter=_SUDOKU_S,
        solution=_SUDOKU_X,
        tests=_SUDOKU_TESTS,
    ),
    problem(
        id="palindrome-piece-cuttings",
        title="Cutting a word into palindromes",
        difficulty="medium",
        track="dsa",
        patterns=["backtracking", "strings", "dp"],
        related=["algo-rec-backtracking"],
        statement="""
            A word game asks you to cut a word into pieces so that **every piece is a palindrome** (reads the same
            forwards and backwards; a single letter always counts). Pieces keep their order and together spell the
            whole word.

            List every way to cut the word. Order the ways by their **piece lengths from left to right**: the way
            with the shorter first piece comes first; if the first pieces have the same length, compare the second
            pieces' lengths, and so on.
        """,
        input_format="A single word of lowercase letters.",
        output_format="""
            First print the number of ways. Then print each way on its own line, pieces separated by spaces.
        """,
        constraints=["1 ≤ length ≤ 12"],
        hints=[
            "Choose the first piece: it must be a palindrome starting at index 0. Then solve the same problem for the rest of the word.",
            "Recurse on a start index `i`: try every end `j ≥ i` where `s[i..j]` is a palindrome, push that piece, recurse from `j + 1`, then pop.",
            "Precompute `pal[i][j]` once: `s[i] == s[j]` and (the span is short or `pal[i+1][j-1]`). Trying `j` in increasing order gives the required order.",
        ],
        approach="""
            Every cutting starts with a palindromic first piece `s[0..j]`, followed by a cutting of the rest. So a
            recursive `cut(i)` tries every `j` from `i` upwards with `s[i..j]` a palindrome, pushes that piece, calls
            `cut(j + 1)`, and pops it. Reaching `i == n` means the pieces cover the word: record them.

            Checking palindromes repeatedly is wasteful, so precompute a table: `pal[i][j]` is true when
            `s[i] == s[j]` and either the span has length at most 2 or `pal[i+1][j-1]` is true. Fill `i` from the
            end so the inner value is ready. That's `O(n²)` once.

            Trying shorter first pieces before longer ones, at every level, produces the cuttings ordered by piece
            lengths from the left, exactly the requested order. The output can be as large as `2^(n-1)` ways (a
            word of all the same letter), so the total time is **O(n · 2^n)** in the worst case, matching the
            output. A common trap is printing ways in the order of a different strategy (for example, longest
            piece first) or forgetting that single letters are palindromes.
        """,
        complexity="O(n² + n · 2^n) time in the worst case",
        starter=_PALI_S,
        solution=_PALI_X,
        tests=["noon", "abc", "a", "abb", "racecar", "abba", "malayalam", "aaaaaaaaaaaa", "abacdcaba", "kayakmadam", "xyzzyx"],
    ),
    problem(
        id="equal-load-delivery-vans",
        title="Equal loads for delivery vans",
        difficulty="hard",
        track="dsa",
        patterns=["backtracking", "bitmask", "dp"],
        related=["algo-rec-backtracking", "algo-rec-constraint"],
        statement="""
            A courier hub has `n` parcels with weights in kilograms and `k` identical vans. The manager insists that
            **every parcel is loaded** and that **every van carries exactly the same total weight**. Parcels can't be
            split.

            For each scenario, print `YES` if such a loading exists and `NO` otherwise.
        """,
        input_format="""
            The first line has `t`, the number of scenarios. Each scenario has a line with `n` and `k`, then a line
            with `n` integers: the parcel weights.
        """,
        output_format="Print `t` lines, each `YES` or `NO`.",
        constraints=["1 ≤ t ≤ 10", "1 ≤ k ≤ n ≤ 16", "1 ≤ weight ≤ 10^4", "the total of all n over the scenarios is at most 100"],
        hints=[
            "First the quick checks: the total must divide evenly by `k`, and no single parcel may be heavier than `total / k`.",
            "Pack vans one at a time. Plain backtracking (put each parcel into some van) works with pruning, but the same sets of parcels get explored again and again.",
            "Use a bitmask of packed parcels. If you always fill the current van before starting the next, the load of the current van is fully determined by the set: `fill[mask]`. Grow `mask` one parcel at a time, allowing a parcel only if it fits in the current van.",
        ],
        approach="""
            Let `cap = total / k`; if the total doesn't divide or some parcel exceeds `cap`, the answer is `NO`.

            Now imagine packing vans one after another, never starting a new van until the current one is exactly
            full. Then for any set `mask` of packed parcels, the load in the current van is just
            `sum(mask) mod cap`; what matters is only *whether* that set can be packed in this way. Store
            `fill[mask]` = that load if reachable, else `-1`.

            Start with `fill[0] = 0`. For each reachable `mask` (in increasing order, so subsets come first) and each
            parcel `i` not in it, if `fill[mask] + w[i] <= cap`, the set `mask | bit i` is reachable with load
            `(fill[mask] + w[i]) mod cap` (it rolls over to `0` when a van becomes full). The answer is `YES` exactly
            when the full set is reachable with load `0`.

            This is **O(2^n · n)** per scenario, about a million steps for `n = 16`. Plain backtracking that assigns
            each parcel to a van can take `k^n` steps on a bad input, which is why remembering states (the bitmask)
            matters here.
        """,
        complexity="O(2^n · n) time and O(2^n) space per scenario",
        starter=_VANS_S,
        solution=_VANS_X,
        tests=[
            "2\n5 2\n4 3 2 3 2\n4 3\n5 5 5 6",
            "2\n6 3\n8 2 5 3 6 6\n3 2\n1 1 1",
            "1\n1 1\n9999",
            "1\n4 4\n7 7 7 7",
            "1\n4 4\n7 7 7 8",
            "2\n5 2\n10 1 1 1 1\n6 2\n3 3 3 3 3 3",
            "1\n8 4\n5 1 4 2 3 3 2 4",
            "1\n6 3\n9 3 3 3 3 3",
            "1\n7 2\n1 2 3 4 5 6 7",
            "1\n16 2\n1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 3",
            "1\n16 4\n100 100 100 100 100 100 100 100 100 100 100 100 100 100 100 100",
        ],
        big=_vans_big,
    ),
]
